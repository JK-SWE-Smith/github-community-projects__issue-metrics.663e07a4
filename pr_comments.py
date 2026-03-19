"""A module for measuring the number of comments on pull requests.

This module provides functions for counting comments on GitHub pull requests,
excluding bot comments, and calculating statistics about comment counts.

Functions:
    count_pr_comments(
        issue: Union[github3.issues.Issue, None],
        pull_request: Union[github3.pulls.PullRequest, None],
        ignore_users: Union[List[str], None] = None,
    ) -> Union[int, None]:
        Count the number of comments on a pull request, excluding bot comments.
    get_stats_pr_comments(
        issues_with_metrics: List[IssueWithMetrics],
    ) -> Union[dict[str, float], None]:
        Calculate stats describing the comment count for a list of pull requests.
"""

from typing import List, Union

import github3
import numpy
from classes import IssueWithMetrics


def count_pr_comments(
    issue: Union[github3.issues.Issue, None],  # type: ignore
    pull_request: Union[github3.pulls.PullRequest, None] = None,
    ignore_users: Union[List[str], None] = None,
) -> Union[int, None]:
    """Count the number of comments on a pull request, excluding bot comments.

    Args:
        issue (Union[github3.issues.Issue, None]): A GitHub issue.
        pull_request (Union[github3.pulls.PullRequest, None]): A GitHub pull request.
        ignore_users (Union[List[str], None]): A list of GitHub usernames to ignore.

    Returns:
        Union[int, None]: The number of comments on the pull request, excluding bots.
                         Returns None if not a pull request.
    """
    if not pull_request or not issue:
        return None

    if ignore_users is None:
        ignore_users = []

    comment_count = 0

    # Count issue comments
    try:
        comments = issue.issue.comments()  # type: ignore
        for comment in comments:
            # Skip bot comments and ignored users
            if (
                str(comment.user.type.lower()) != "bot"
                and comment.user.login not in ignore_users
            ):
                comment_count += 1
    except (AttributeError, TypeError):
        # If we can't get comments, just continue
        pass

    # Count pull request review comments
    try:
        review_comments = pull_request.review_comments()
        for comment in review_comments:
            # Skip bot comments and ignored users
            if (
                str(comment.user.type.lower()) != "bot"
                and comment.user.login not in ignore_users
            ):
                comment_count += 1
    except (AttributeError, TypeError):
        # If we can't get review comments, just continue
        pass

    return comment_count


def get_stats_pr_comments(issues_with_metrics: List[IssueWithMetrics]) ->Union[
    dict[str, float], None]:
    """Calculate stats describing the comment count for a list of pull requests.

    Args:
        issues_with_metrics (List[IssueWithMetrics]): A list of GitHub issues with metrics attached.

    Returns:
        Union[Dict[str, float], None]: The stats describing comment counts for PRs.
    """
    if not issues_with_metrics:
        return None
    
    # Extract comment counts from each issue
    comment_counts = []
    for issue in issues_with_metrics:
        if hasattr(issue, 'pull_request_comments') and issue.pull_request_comments is not None:
            comment_counts.append(issue.pull_request_comments)
    
    if not comment_counts:
        return None
    
    # Convert to numpy array for calculations
    comment_array = numpy.array(comment_counts)
    
    # Calculate statistics
    stats = {
        'mean': float(numpy.mean(comment_array)),
        'median': float(numpy.median(comment_array)),
        'std': float(numpy.std(comment_array)),
        'min': float(numpy.min(comment_array)),
        'max': float(numpy.max(comment_array)),
        'total': float(numpy.sum(comment_array)),
    }
    
    return stats
