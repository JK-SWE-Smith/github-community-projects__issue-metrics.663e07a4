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


def get_stats_time_to_answer(issues_with_metrics: List[IssueWithMetrics]
    ) ->Union[dict[str, timedelta], None]:
    """
    Calculate stats describing the time to answer for a list of issues.
    """
    # Get all time to answer values
    times_to_answer = []
    for issue in issues_with_metrics:
        time = measure_time_to_answer(issue.__dict__)
        if time is not None:
            times_to_answer.append(time)
    
    if not times_to_answer:
        return None
    
    # Convert to seconds for statistical calculations
    times_in_seconds = [t.total_seconds() for t in times_to_answer]
    
    # Calculate statistics
    mean_seconds = numpy.mean(times_in_seconds)
    median_seconds = numpy.median(times_in_seconds)
    min_seconds = numpy.min(times_in_seconds)
    max_seconds = numpy.max(times_in_seconds)
    std_seconds = numpy.std(times_in_seconds)
    
    # Convert back to timedelta
    return {
        'mean': timedelta(seconds=mean_seconds),
        'median': timedelta(seconds=median_seconds),
        'min': timedelta(seconds=min_seconds),
        'max': timedelta(seconds=max_seconds),
        'std': timedelta(seconds=std_seconds)
    }


def measure_time_to_answer(discussion: dict) -> Union[timedelta, None]:
    """Measure the time to answer for a discussion.

    Args:
        discussion (dict): A discussion object from the GitHub API.

    Returns:
        Union[timedelta, None]: The time to answer for the discussion.

    """
    if not discussion["answerChosenAt"]:
        return None

    if not discussion["createdAt"]:
        return None

    # Get the time to answer
    answer_time = datetime.fromisoformat(discussion["answerChosenAt"])
    created_time = datetime.fromisoformat(discussion["createdAt"])

    return created_time - answer_time
