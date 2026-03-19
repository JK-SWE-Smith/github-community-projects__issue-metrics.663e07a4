"""A module for measuring the number of very active mentors

This module provides functions for measuring the number of active mentors on a
project.

This is measured by number of PR comments. We are working under the assumption
that PR comments are left in good faith to move contributors further instead of
nitpicking and discouraging them.

Open questions:
   - should there be an option to limit this to certain users, e.g. core
     maintainers?
   - should there be a limit to how many comments per PR we consider to avoid
     having the statistic dominated by contested PRs?
   - should this metric count consecutive comments coming from the same user as
     only one to avoid people unnecessarily splitting their comments to game the
     metric?
   - instead of PR comments should we count PRs on which a username was seen as
     commenter?

Functions:
    collect_response_usernames(
        issue: Union[github3.issues.Issue, None],
        discussion: Union[dict, None],
        pull_request: Union[github3.pulls.PullRequest, None],
        max_comments_to_evaluate,
    ) -> ____________
         Collect the number of responses per username for single item. Take only
         top n comments (max_comments_to_evaluate) into consideration.
    get_number_of_active_reviewers(
        mentors: List [mentors with metrics)
        ) -> int active_number
        Count the number of mentors active at least n times

"""

from collections import Counter
from datetime import datetime
from typing import Dict, List, Union

import github3
from classes import IssueWithMetrics


def count_comments_per_user(issue: Union[github3.issues.Issue, None],
    discussion: Union[dict, None]=None, pull_request: Union[github3.pulls.
    PullRequest, None]=None, ready_for_review_at: Union[datetime, None]=
    None, ignore_users: (List[str] | None)=None, max_comments_to_eval=20,
    heavily_involved=3) ->dict:
    """Count the number of times a user was seen commenting on a single item.

    Args:
        issue (Union[github3.issues.Issue, None]): A GitHub issue.
        pull_request (Union[github3.pulls.PullRequest, None]): A GitHub pull
        request.
        ignore_users (List[str]): A list of GitHub usernames to ignore.
        max_comments_to_eval: Maximum number of comments per item to look at.
        heavily_involved: Maximum number of comments to count for one
        user per issue.

    Returns:
        dict: A dictionary of usernames seen and number of comments they left.

    """
    # Initialize ignore_users if None
    if ignore_users is None:
        ignore_users = []

    # Determine the item user (issue/PR creator) for ignore_comment check
    issue_user = None
    comments = []

    if issue is not None:
        issue_user = issue.user
        comments = list(issue.comments())
    elif discussion is not None:
        # For discussions, the author is stored in the 'user' field
        issue_user = discussion.get('user')
        comments = discussion.get('comments', [])
    elif pull_request is not None:
        issue_user = pull_request.user
        comments = list(pull_request.comments())

    # Limit to max_comments_to_eval
    comments = comments[:max_comments_to_eval]

    # Count comments per user
    comment_counts: Counter = Counter({})

    for comment in comments:
        # Get comment user and creation time
        if isinstance(comment, dict):
            # Discussion comment format
            comment_user = comment.get('user')
            comment_created_at = comment.get('created_at')
            if isinstance(comment_created_at, str):
                comment_created_at = datetime.fromisoformat(comment_created_at.replace('Z', '+00:00'))
        else:
            # GitHub issue/PR comment format
            comment_user = comment.user
            comment_created_at = comment.created_at

        # Skip if no user info
        if comment_user is None:
            continue

        # Check if this comment should be ignored
        if ignore_comment(issue_user, comment_user, ignore_users, comment_created_at, ready_for_review_at):
            continue

        # Get username and increment count (capped at heavily_involved)
        username = comment_user.login if hasattr(comment_user, 'login') else comment_user.get('login')
        if username:
            comment_counts[username] = min(comment_counts.get(username, 0) + 1, heavily_involved)

    return dict(comment_counts)


def ignore_comment(
    issue_user: github3.users.User,
    comment_user: github3.users.User,
    ignore_users: List[str],
    comment_created_at: datetime,
    ready_for_review_at: Union[datetime, None],
) -> bool:
    """Check if a comment should be ignored."""
    return bool(
        # ignore comments by IGNORE_USERS
        comment_user.login in ignore_users
        # ignore comments by bots
        or comment_user.type == "Bot"
        # ignore comments by the issue creator
        or comment_user.login == issue_user.login
        # ignore pending reviews
        or not comment_created_at
        # ignore comments created before the issue was ready for review
        or (ready_for_review_at and comment_created_at < ready_for_review_at)
    )


def get_mentor_count(issues_with_metrics: List[IssueWithMetrics], cutoff: int
    ) ->int:
    """Calculate the number of active mentors on the project.

    Args:
        issues_with_metrics (List[IssueWithMetrics]): A list of issues w/
        metrics
        cutoff (int: the minimum number of comments a user has to leave
        to count as active mentor.)

    Returns:
        int: Number of active mentors

    """
    """TODO: Implement this function"""
    total_comments_by_user: Counter = Counter()
    
    for issue_with_metrics in issues_with_metrics:
        comments_per_user = count_comments_per_user(
            issue=issue_with_metrics.issue,
            discussion=issue_with_metrics.discussion,
            pull_request=issue_with_metrics.pull_request,
            ready_for_review_at=issue_with_metrics.ready_for_review_at,
            ignore_users=issue_with_metrics.ignore_users,
        )
        total_comments_by_user.update(comments_per_user)
    
    active_mentors = sum(1 for count in total_comments_by_user.values() if count >= cutoff)
    
    return active_mentors
