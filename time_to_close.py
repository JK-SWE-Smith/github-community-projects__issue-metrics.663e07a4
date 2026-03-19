"""A module for measuring the time it takes to close a GitHub issue or discussion.

This module provides functions for measuring the time it takes to close a GitHub issue
or discussion, as well as calculating stats describing the time to close for a list of issues.

Functions:
    measure_time_to_close(
        issue: Union[github3.issues.Issue, None],
        discussion: Union[dict, None]
    ) -> Union[timedelta, None]:
        Measure the time it takes to close an issue or discussion.
    get_stats_time_to_close(
        issues_with_metrics: List[IssueWithMetrics]
    ) -> Union[timedelta, None]:
        Calculate stats describing the time to close for a list of issues with metrics.

"""

from datetime import datetime, timedelta
from typing import List, Union

import github3
import numpy
from classes import IssueWithMetrics


def measure_time_to_close(
    issue: Union[github3.issues.Issue, None], discussion: Union[dict, None]  # type: ignore
) -> Union[timedelta, None]:
    """Measure the time it takes to close an issue or discussion.

    Args:
        issue (Union[github3.issues.Issue, None]): A GitHub issue.
        discussion (Union[dict, None]): A GitHub discussion.

    Returns:
        Union[datetime.timedelta, None]: The time it takes to close the issue.

    """
    closed_at, created_at = None, None
    if issue:
        if issue.state != "closed":
            return None
        closed_at = datetime.fromisoformat(issue.closed_at)
        created_at = datetime.fromisoformat(issue.created_at)

    if discussion:
        if discussion["closedAt"] is None:
            return None
        closed_at = datetime.fromisoformat(discussion["closedAt"])
        created_at = datetime.fromisoformat(discussion["createdAt"])

    if closed_at and created_at:
        return closed_at - created_at
    return None


def get_stats_time_to_close(issues_with_metrics: List[IssueWithMetrics]
    ) ->Union[dict[str, timedelta], None]:
    """Calculate stats describing the time to close for a list of issues.

    Args:
        issues_with_metrics (List[IssueWithMetrics]): A list of issues with metrics.
            Each issue should be a issue_with_metrics tuple.

    Returns:
        Union[Dict{string: float}, None]: Stats describing the time to close for the issues.

    """
    time_to_close_list = []
    
    for item in issues_with_metrics:
        # IssueWithMetrics could be a tuple (issue, discussion) or an object with attributes
        try:
            issue = item.issue
            discussion = item.discussion
        except AttributeError:
            # Try unpacking as tuple
            issue, discussion = item[0], item[1]
        
        time_to_close = measure_time_to_close(issue, discussion)
        if time_to_close is not None:
            time_to_close_list.append(time_to_close)
    
    if not time_to_close_list:
        return None
    
    # Calculate statistics using numpy
    seconds_list = [t.total_seconds() for t in time_to_close_list]
    
    return {
        'mean': timedelta(seconds=numpy.mean(seconds_list)),
        'median': timedelta(seconds=numpy.median(seconds_list)),
        'min': timedelta(seconds=min(seconds_list)),
        'max': timedelta(seconds=max(seconds_list)),
        'std': timedelta(seconds=numpy.std(seconds_list))
    }
