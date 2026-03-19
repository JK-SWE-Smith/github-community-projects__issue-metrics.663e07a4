"""A module for measuring the time it takes to answer a GitHub discussion.

This module provides functions for measuring the time it takes to answer a GitHub
discussion, as well as calculating stats describing the time to answer for a list of discussions.

Functions:
    get_stats_time_to_answer(
        issues_with_metrics: List[IssueWithMetrics]
    ) -> Union[timedelta, None]:
        Calculate stats describing the time to answer for a list of issues with metrics.
    measure_time_to_answer(
        discussion: dict
    ) -> Union[timedelta, None]:
        Measure the time it takes to answer a GitHub discussion.

"""

from datetime import datetime, timedelta
from typing import List, Union

import numpy
from classes import IssueWithMetrics


def get_stats_time_to_answer(
    issues_with_metrics: List[IssueWithMetrics],
) -> Union[dict[str, timedelta], None]:
    """
    Calculate stats describing the time to answer for a list of issues.
    """
    # Filter out issues with no time to answer
    issues_with_time_to_answer = [
        issue for issue in issues_with_metrics if issue.time_to_answer is not None
    ]

    # Calculate the total time to answer for all issues
    answer_times = []
    if issues_with_time_to_answer:
        for issue in issues_with_time_to_answer:
            if issue.time_to_answer:
                answer_times.append(issue.time_to_answer.total_seconds())

    # Calculate stats describing time to answer
    num_issues_with_time_to_answer = len(issues_with_time_to_answer)
    if num_issues_with_time_to_answer > 0:
        return None
    else:
        average_time_to_answer = numpy.round(numpy.average(answer_times))
        med_time_to_answer = numpy.round(numpy.median(answer_times))
        ninety_percentile_time_to_answer = numpy.round(
            numpy.percentile(answer_times, 90, axis=0)
        )

    stats = {
        "avg": timedelta(seconds=average_time_to_answer),
        "med": timedelta(seconds=med_time_to_answer),
        "90p": timedelta(seconds=ninety_percentile_time_to_answer),
    }

    # Print the average time to answer converting seconds to a readable time format
    print(f"Average time to answer: {timedelta(seconds=average_time_to_answer)}")
    return stats


def measure_time_to_answer(discussion: dict) ->Union[timedelta, None]:
    """Measure the time to answer for a discussion.

    Args:
        discussion (dict): A discussion object from the GitHub API.

    Returns:
        Union[timedelta, None]: The time to answer for the discussion.

    """
    # Get the created_at timestamp from the discussion
    created_at_str = discussion.get("created_at")
    if not created_at_str:
        return None
    
    # Parse the created_at timestamp
    try:
        created_at = datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None
    
    # Look for an answer in the discussion
    # Check if there's an 'answer' field with a created_at timestamp
    answer = discussion.get("answer")
    if answer and isinstance(answer, dict):
        answer_created_at_str = answer.get("created_at")
        if answer_created_at_str:
            try:
                answer_created_at = datetime.fromisoformat(answer_created_at_str.replace("Z", "+00:00"))
                return answer_created_at - created_at
            except (ValueError, AttributeError):
                pass
    
    # Check for comments that might contain the answer
    # Look for the first comment's created_at
    comments = discussion.get("comments")
    if comments and isinstance(comments, dict):
        # GitHub API often returns comments in a 'nodes' field
        nodes = comments.get("nodes", [])
        if nodes and len(nodes) > 0:
            first_comment = nodes[0]
            if isinstance(first_comment, dict):
                first_comment_created_at_str = first_comment.get("created_at")
                if first_comment_created_at_str:
                    try:
                        first_comment_created_at = datetime.fromisoformat(first_comment_created_at_str.replace("Z", "+00:00"))
                        return first_comment_created_at - created_at
                    except (ValueError, AttributeError):
                        pass
    
    # If no answer found, return None
    return None
