"""Functions for calculating time spent in labels."""

from datetime import datetime, timedelta
from typing import List

import github3
import numpy
import pytz
from classes import IssueWithMetrics


def get_label_events(
    issue: github3.issues.Issue, labels: List[str]  # type: ignore
) -> List[github3.issues.event]:  # type: ignore
    """
    Get the label events for a given issue if the label is of interest.

    Args:
        issue (github3.issues.Issue): A GitHub issue.
        labels (List[str]): A list of labels of interest.

    Returns:
        List[github3.issues.event]: A list of label events for the given issue.
    """
    label_events = []
    for event in issue.issue.events():
        if event.event in ("labeled", "unlabeled") and event.label["name"] in labels:
            label_events.append(event)

    return label_events


def get_label_metrics(issue: github3.issues.Issue, labels: List[str]) ->dict:
    """
    Calculate the time spent with the given labels on a given issue.

    Args:
        issue (github3.issues.Issue): A GitHub issue.
        labels (List[str]): A list of labels to measure time spent in.

    Returns:
        dict: A dictionary containing the time spent in each label or None.
    """
    label_events = get_label_events(issue, labels)
    
    # Sort events by creation time
    label_events.sort(key=lambda e: e.created_at)
    
    # Initialize time tracking for each label
    time_in_labels: dict[str, timedelta | None] = {label: None for label in labels}
    
    # Track when each label was added
    label_start_times: dict[str, datetime] = {}
    
    for event in label_events:
        label_name = event.label["name"]
        
        if event.event == "labeled":
            # Record when this label was added
            label_start_times[label_name] = event.created_at
            # Initialize time tracking for this label if not already done
            if time_in_labels[label_name] is None:
                time_in_labels[label_name] = timedelta(0)
        elif event.event == "unlabeled" and label_name in label_start_times:
            # Calculate duration from when label was added to when it was removed
            duration = event.created_at - label_start_times[label_name]
            time_in_labels[label_name] += duration
            del label_start_times[label_name]
    
    # For labels still active, calculate time from last event to now or issue close time
    current_time = datetime.now(pytz.UTC)
    end_time = issue.closed_at if issue.closed_at else current_time
    
    for label_name, start_time in label_start_times.items():
        if time_in_labels[label_name] is None:
            time_in_labels[label_name] = timedelta(0)
        duration = end_time - start_time
        time_in_labels[label_name] += duration
    
    return time_in_labels


def get_stats_time_in_labels(
    issues_with_metrics: List[IssueWithMetrics],
    labels: dict[str, timedelta],
) -> dict[str, dict[str, timedelta | None]]:
    """Calculate stats describing time spent in each label."""
    time_in_labels = {}
    for issue in issues_with_metrics:
        if issue.label_metrics:
            for label in issue.label_metrics:
                if issue.label_metrics[label] is None:
                    continue
                if label not in time_in_labels:
                    time_in_labels[label] = [issue.label_metrics[label].total_seconds()]
                else:
                    time_in_labels[label].append(
                        issue.label_metrics[label].total_seconds()
                    )

    average_time_in_labels: dict[str, timedelta | None] = {}
    med_time_in_labels: dict[str, timedelta | None] = {}
    ninety_percentile_in_labels: dict[str, timedelta | None] = {}
    for label, time_list in time_in_labels.items():
        average_time_in_labels[label] = timedelta(
            seconds=numpy.round(numpy.average(time_list))
        )
        med_time_in_labels[label] = timedelta(
            seconds=numpy.round(numpy.median(time_list))
        )
        ninety_percentile_in_labels[label] = timedelta(
            seconds=numpy.round(numpy.percentile(time_list, 90, axis=0))
        )

    for label in labels:
        if label not in average_time_in_labels:
            average_time_in_labels[label] = None
            med_time_in_labels[label] = None
            ninety_percentile_in_labels[label] = None

    stats = {
        "avg": average_time_in_labels,
        "med": med_time_in_labels,
        "90p": ninety_percentile_in_labels,
    }
    return stats
