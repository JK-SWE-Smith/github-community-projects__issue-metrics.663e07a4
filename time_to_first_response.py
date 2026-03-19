"""A module for measuring the time it takes to get the first response to a GitHub issue.

This module provides functions for measuring the time it takes to get the first response
to a GitHub issue, as well as calculating the average time to first response for a list
of issues.

Functions:
    measure_time_to_first_response(
        issue: Union[github3.issues.Issue, None],
        discussion: Union[dict, None]
        pull_request: Union[github3.pulls.PullRequest, None],
    ) -> Union[timedelta, None]:
        Measure the time to first response for a single issue or a discussion.
    get_stats_time_to_first_response(
        issues: List[IssueWithMetrics]
    ) -> Union[timedelta, None]:
        Calculate stats describing time to first response for a list of issues with metrics.

"""

from datetime import datetime, timedelta
from typing import List, Union

import github3
import numpy
from classes import IssueWithMetrics


def measure_time_to_first_response(issue: Union[github3.issues.Issue, None],
    discussion: Union[dict, None], pull_request: Union[github3.pulls.
    PullRequest, None]=None, ready_for_review_at: Union[datetime, None]=
    None, ignore_users: Union[List[str], None]=None) ->Union[timedelta, None]:
    """Measure the time to first response for a single issue, pull request, or a discussion.

    Args:
        issue (Union[github3.issues.Issue, None]): A GitHub issue.
        discussion (Union[dict, None]): A GitHub discussion.
        pull_request (Union[github3.pulls.PullRequest, None]): A GitHub pull request.
        ignore_users (List[str]): A list of GitHub usernames to ignore.

    Returns:
        Union[timedelta, None]: The time to first response for the issue/discussion.

    """
    # Initialize ignore_users to empty list if None
    if ignore_users is None:
        ignore_users = []
    
    # Handle issue case
    if issue is not None:
        issue_created_at = issue.created_at
        issue_user = issue.user
        
        # Iterate through comments to find the first valid response
        for comment in issue.comments():
            if not ignore_comment(
                issue_user=issue_user,
                comment_user=comment.user,
                ignore_users=ignore_users,
                comment_created_at=comment.created_at,
                ready_for_review_at=ready_for_review_at
            ):
                return comment.created_at - issue_created_at
        
        return None
    
    # Handle pull request case
    if pull_request is not None:
        # Use ready_for_review_at if available, otherwise use created_at
        pr_created_at = ready_for_review_at if ready_for_review_at is not None else pull_request.created_at
        pr_user = pull_request.user
        
        # Check review comments first, then regular comments
        for comment in pull_request.review_comments():
            if not ignore_comment(
                issue_user=pr_user,
                comment_user=comment.user,
                ignore_users=ignore_users,
                comment_created_at=comment.created_at,
                ready_for_review_at=ready_for_review_at
            ):
                return comment.created_at - pr_created_at
        
        for comment in pull_request.comments():
            if not ignore_comment(
                issue_user=pr_user,
                comment_user=comment.user,
                ignore_users=ignore_users,
                comment_created_at=comment.created_at,
                ready_for_review_at=ready_for_review_at
            ):
                return comment.created_at - pr_created_at
        
        return None
    
    # Handle discussion case
    if discussion is not None:
        discussion_created_at = discussion.get('created_at')
        if discussion_created_at is None:
            return None
        
        # For discussions, the author is typically in 'author' field
        author_login = discussion.get('author', {})
        if isinstance(author_login, dict):
            author_login = author_login.get('login', '')
        
        # Create a simple user-like object for the author
        # Discussion comments are usually in 'comments' or 'comments' edges
        discussion_comments = discussion.get('comments', [])
        
        # Handle GraphQL-style response with edges/nodes
        if not discussion_comments and 'comments' in discussion:
            comments_data = discussion['comments']
            if 'edges' in comments_data:
                discussion_comments = [edge['node'] for edge in comments_data.get('edges', [])]
            elif 'nodes' in comments_data:
                discussion_comments = comments_data.get('nodes', [])
        
        for comment in discussion_comments:
            # Get comment author
            comment_author = comment.get('author', {})
            if isinstance(comment_author, dict):
                comment_author_login = comment_author.get('login', '')
            else:
                comment_author_login = str(comment_author) if comment_author else ''
            
            comment_created_at = comment.get('created_at')
            if comment_created_at is None:
                continue
            
            # Create a simple user object for the comment author
            class SimpleUser:
                def __init__(self, login):
                    self.login = login
                    self.type = 'User'
            
            # Check if we should ignore this comment
            user_is_ignored = comment_author_login in ignore_users
            user_is_a_bot = False  # Discussions typically don't have bot info easily accessible
            user_is_author = comment_author_login == author_login
            is_pending_comment = not isinstance(comment_created_at, datetime)
            issue_was_created_before_ready_for_review = False
            
            if not (user_is_ignored or user_is_a_bot or user_is_author or is_pending_comment or issue_was_created_before_ready_for_review):
                return comment_created_at - discussion_created_at
        
        return None
    
    return None


def ignore_comment(
    issue_user: github3.users.User,
    comment_user: github3.users.User,
    ignore_users: List[str],
    comment_created_at: datetime,
    ready_for_review_at: Union[datetime, None],
) -> bool:
    """Check if a comment should be ignored."""

    user_is_ignored: bool = comment_user.login in ignore_users
    user_is_a_bot: bool = str(comment_user.type.lower()) == "bot"
    user_is_issue_creator: bool = str(comment_user.login) == str(issue_user.login)
    issue_was_created_before_ready_for_review: bool = False
    is_pending_comment: bool = not isinstance(comment_created_at, datetime)
    if ready_for_review_at and not is_pending_comment:
        issue_was_created_before_ready_for_review = (
            comment_created_at < ready_for_review_at
        )
    result: bool = (
        user_is_ignored
        or user_is_a_bot
        or user_is_issue_creator
        or is_pending_comment
        or issue_was_created_before_ready_for_review
    )
    return result


def get_stats_time_to_first_response(
    issues: List[IssueWithMetrics],
) -> Union[dict[str, timedelta], None]:
    """Calculate the stats describing time to first response for a list of issues.

    Args:
        issues (List[IssueWithMetrics]): A list of GitHub issues with metrics attached.

    Returns:
        Union[Dict{String: datetime.timedelta}, None]: The stats describing time to first response for the issues in seconds.

    """
    response_times = []
    none_count = 0
    for issue in issues:
        if issue.time_to_first_response:
            response_times.append(issue.time_to_first_response.total_seconds())
        else:
            none_count += 1

    if len(issues) - none_count <= 0:
        return None

    average_seconds_to_first_response = numpy.round(numpy.average(response_times))
    med_seconds_to_first_response = numpy.round(numpy.median(response_times))
    ninety_percentile_seconds_to_first_response = numpy.round(
        numpy.percentile(response_times, 90, axis=0)
    )

    stats = {
        "avg": timedelta(seconds=average_seconds_to_first_response),
        "med": timedelta(seconds=med_seconds_to_first_response),
        "90p": timedelta(seconds=ninety_percentile_seconds_to_first_response),
    }

    # Print the average time to first response converting seconds to a readable time format
    print(
        f"Average time to first response: {timedelta(seconds=average_seconds_to_first_response)}"
    )

    return stats
