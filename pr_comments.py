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


def count_pr_comments(issue: Union[github3.issues.Issue, None],
    pull_request: Union[github3.pulls.PullRequest, None]=None, ignore_users:
    Union[List[str], None]=None) ->Union[int, None]:
    """Count the number of comments on a pull request, excluding bot comments.

    Args:
        issue (Union[github3.issues.Issue, None]): A GitHub issue.
        pull_request (Union[github3.pulls.PullRequest, None]): A GitHub pull request.
        ignore_users (Union[List[str], None]): A list of GitHub usernames to ignore.

    Returns:
        Union[int, None]: The number of comments on the pull request, excluding bots.
                         Returns None if not a pull request.
    """
    # If neither issue nor pull_request is provided, return None
    if issue is None and pull_request is None:
        return None
    
    # Use pull_request if provided, otherwise try to use issue
    target = pull_request if pull_request is not None else issue
    
    # If target is not a pull request, return None
    if not isinstance(target, github3.pulls.PullRequest):
        return None
    
    # Initialize ignore_users if None
    if ignore_users is None:
        ignore_users = []
    
    count = 0
    
    # Get issue comments (comments on the PR itself)
    for comment in target.issue_comments():
        user_login = comment.user.login
        
        # Skip if user is in ignore_users
        if user_login in ignore_users:
            continue
        
        # Skip if user is a bot (typically ends with [bot])
        if user_login.endswith('[bot]'):
            continue
        
        count += 1
    
    # Get review comments (comments on the diff/files)
    for comment in target.comments():
        user_login = comment.user.login
        
        # Skip if user is in ignore_users
        if user_login in ignore_users:
            continue
        
        # Skip if user is a bot (typically ends with [bot])
        if user_login.endswith('[bot]'):
            continue
        
        count += 1
    
    return count


def get_stats_pr_comments(
    issues_with_metrics: List[IssueWithMetrics],
) -> Union[dict[str, float], None]:
    """Calculate stats describing the comment count for a list of pull requests.

    Args:
        issues_with_metrics (List[IssueWithMetrics]): A list of GitHub issues with metrics attached.

    Returns:
        Union[Dict[str, float], None]: The stats describing comment counts for PRs.
    """
    # Filter out issues that are not pull requests or have no comment count
    prs_with_comment_counts = [
        issue.pr_comment_count
        for issue in issues_with_metrics
        if issue.pr_comment_count is not None
    ]

    if not prs_with_comment_counts:
        return None

    # Calculate statistics
    average_comment_count = numpy.round(numpy.average(prs_with_comment_counts), 1)
    median_comment_count = numpy.round(numpy.median(prs_with_comment_counts), 1)
    ninety_percentile_comment_count = numpy.round(
        numpy.percentile(prs_with_comment_counts, 90), 1
    )

    stats = {
        "avg": average_comment_count,
        "med": median_comment_count,
        "90p": ninety_percentile_comment_count,
    }

    return stats
