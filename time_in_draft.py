"""
This module contains a function that measures the time a pull request has been in draft state.
"""

from datetime import datetime, timedelta
from typing import List, Union

import github3
import numpy
import pytz
from classes import IssueWithMetrics


def measure_time_in_draft(issue: github3.issues.Issue, pull_request: Union[
    github3.pulls.PullRequest, None]=None) ->Union[timedelta, None]:
    """If a pull request has had time in the draft state, return the cumulative amount of time it was in draft.

    args:
        issue (github3.issues.Issue): A GitHub issue which has been pre-qualified as a pull request.
        pull_request (github3.pulls.PullRequest, optional): The pull request object.

    returns:
        Union[timedelta, None]: Total time the pull request has spent in draft state.
    """
    # Get the pull request if not provided
    if pull_request is None:
        pull_request = issue.as_pull_request()
    
    if pull_request is None:
        return None
    
    # Get the timeline to find draft-related events
    try:
        timeline = pull_request.timeline()
    except Exception:
        return None
    
    if not timeline:
        return None
    
    # Find events related to draft state
    draft_starts = []  # Events when PR was converted to draft
    draft_ends = []    # Events when PR was marked as ready for review
    
    for event in timeline:
        event_type = getattr(event, 'event', None)
        if event_type == 'converted_to_draft':
            draft_starts.append(event.created_at)
        elif event_type == 'ready_for_review':
            draft_ends.append(event.created_at)
    
    # Sort events by time
    draft_starts.sort()
    draft_ends.sort()
    
    # Calculate total time in draft
    total_time_in_draft = timedelta(0)
    
    # Track current draft start time
    current_draft_start = None
    
    # Combine all events and sort them
    all_events = []
    for dt in draft_starts:
        all_events.append(('start', dt))
    for dt in draft_ends:
        all_events.append(('end', dt))
    
    # If PR is currently in draft, add current time as an end event
    if pull_request.draft:
        all_events.append(('end', datetime.now(pytz.utc)))
    
    all_events.sort(key=lambda x: x[1])
    
    # Calculate time between draft start and end events
    draft_start_time = None
    for event_type, event_time in all_events:
        if event_type == 'start':
            draft_start_time = event_time
        elif event_type == 'end' and draft_start_time is not None:
            total_time_in_draft += event_time - draft_start_time
            draft_start_time = None
    
    if total_time_in_draft == timedelta(0):
        return None
    
    return total_time_in_draft


def get_stats_time_in_draft(
    issues_with_metrics: List[IssueWithMetrics],
) -> Union[dict[str, timedelta], None]:
    """
    Calculate stats describing the time in draft for a list of issues.
    """
    # Filter out issues with no time in draft
    issues_with_time_to_draft = [
        issue for issue in issues_with_metrics if issue.time_in_draft is not None
    ]

    # Calculate the total time in draft for all issues
    draft_times = []
    if issues_with_time_to_draft:
        for issue in issues_with_time_to_draft:
            if issue.time_in_draft:
                draft_times.append(issue.time_in_draft.total_seconds())

    # Calculate stats describing time in draft
    num_issues_with_time_in_draft = len(issues_with_time_to_draft)
    if num_issues_with_time_in_draft > 0:
        average_time_in_draft = numpy.round(numpy.average(draft_times))
        med_time_in_draft = numpy.round(numpy.median(draft_times))
        ninety_percentile_time_in_draft = numpy.round(
            numpy.percentile(draft_times, 90, axis=0)
        )
    else:
        return None

    stats = {
        "avg": timedelta(seconds=average_time_in_draft),
        "med": timedelta(seconds=med_time_in_draft),
        "90p": timedelta(seconds=ninety_percentile_time_in_draft),
    }

    # Print the average time in draft converting seconds to a readable time format
    print(f"Average time in draft: {timedelta(seconds=average_time_in_draft)}")
    return stats
