"""A module for measuring the time it takes to merge a GitHub pull request.

This module provides functions for measuring the time it takes to merge a GitHub pull
request, as well as calculating the average time to merge for a list of pull requests.

Functions:
    measure_time_to_merge(
        pull_request: github3.pulls.PullRequest,
        ready_for_review_at: Union[datetime, None]
    ) -> Union[timedelta, None]:
        Measure the time it takes to merge a pull request.

"""

from datetime import datetime, timedelta
from typing import Union

import github3


def measure_time_to_merge(pull_request: github3.pulls.PullRequest,
    ready_for_review_at: Union[datetime, None]) ->Union[timedelta, None]:
    """Measure the time it takes to merge a pull request.

    Args:
        pull_request (github3.pulls.PullRequest): A GitHub pull request.
        ready_for_review_at (Union[timedelta, None]): When the PR was marked as ready for review

    Returns:
        Union[datetime.timedelta, None]: The time it takes to close the issue.

    """
    # If ready_for_review_at is None, we can't calculate the time
    if ready_for_review_at is None:
        return None
    
    # Get the merged_at time from the pull request
    merged_at = pull_request.merged_at
    
    # If the PR wasn't merged, return None
    if merged_at is None:
        return None
    
    # Calculate and return the time to merge
    return merged_at - ready_for_review_at
