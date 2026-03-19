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


def get_label_metrics(issue: github3.issues.Issue, labels: List[str]) -> dict:
    """
    Calculate the time spent with the given labels on a given issue.

    Args:
        issue (github3.issues.Issue): A GitHub issue.
        labels (List[str]): A list of labels to measure time spent in.

    Returns:
        dict: A dictionary containing the time spent in each label or None.
    """
    label_metrics: dict = {}
    label_events = get_label_events(issue, labels)
    label_last_event_type: dict = {}

    for label in labels:
        label_metrics[label] = None

    # If the event is one of the labels we're looking for, add the time to the dictionary
    unlabeled = {}
    labeled = {}
    if not label_events:
        return label_metrics

    # Calculate the time to add or subtract to the time spent in label based on the label events
    for event in label_events:
        # Skip labeling events that have occurred past issue close time
        if issue.closed_at is not None and (
            event.created_at >= datetime.fromisoformat(issue.closed_at)
        ):
            continue

        if event.event == "labeled":
            labeled[event.label["name"]] = True
            if event.label["name"] in labels:
                if label_metrics[event.label["name"]] is None:
                    label_metrics[event.label["name"]] = timedelta(0)
                label_metrics[
                    event.label["name"]
                ] -= event.created_at - datetime.fromisoformat(issue.created_at)
                label_last_event_type[event.label["name"]] = "labeled"
        elif event.event == "unlabeled":
            unlabeled[event.label["name"]] = True
            if event.label["name"] in labels:
                if label_metrics[event.label["name"]] is None:
                    label_metrics[event.label["name"]] = timedelta(0)
                label_metrics[
                    event.label["name"]
                ] += event.created_at - datetime.fromisoformat(issue.created_at)
                label_last_event_type[event.label["name"]] = "unlabeled"

    for label in labels:
        if label in labeled:
            # if the issue is closed, add the time from the issue creation to the closed_at time
            if issue.state == "closed":
                # Only add the final (closed_at - created_at) span if the label was still applied at closure.
                if label_last_event_type.get(label) != "labeled":
                    continue
                label_metrics[label] += datetime.fromisoformat(
                    issue.closed_at
                ) - datetime.fromisoformat(issue.created_at)
            else:
                # skip label if last labeling event is 'unlabeled' and issue is still open
                if label_last_event_type[label] == "unlabeled":
                    continue

                # if the issue is open, add the time from the issue creation to now
                label_metrics[label] += datetime.now(pytz.utc) - datetime.fromisoformat(
                    issue.created_at
                )

    return label_metrics


def get_stats_time_in_labels(issues_with_metrics: List[IssueWithMetrics],
    labels: dict[str, timedelta]) ->dict[str, dict[str, timedelta | None]]:
    """Calculate stats describing time spent in each label."""
    # Initialize stats dictionary
    stats: dict[str, dict[str, timedelta | None]] = {}
    
    # Initialize stats for each label
    for label in labels.keys():
        stats[label] = {
            "total": timedelta(0),
            "mean": None,
            "min": None,
            "max": None,
            "count": 0,
            "none_count": 0
        }
    
    # Collect all time values for each label
    label_times: dict[str, List[timedelta]] = {label: [] for label in labels.keys()}
    
    # Iterate through issues and gather metrics
    for issue_with_metrics in issues_with_metrics:
        issue = issue_with_metrics.issue
        label_metrics = get_label_metrics(issue, list(labels.keys()))
        
        for label in labels.keys():
            time_spent = label_metrics.get(label)
            if time_spent is not None:
                label_times[label].append(time_spent)
            else:
                stats[label]["none_count"] += 1
    
    # Calculate statistics for each label
    for label in labels.keys():
        times = label_times[label]
        if times:
            stats[label]["total"] = sum(times, timedelta(0))
            stats[label]["mean"] = stats[label]["total"] / len(times)
            stats[label]["min"] = min(times)
            stats[label]["max"] = max(times)
            stats[label]["count"] = len(times)
    
    return stats
