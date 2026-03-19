"""A module for writing GitHub issue metrics to a markdown file.

This module provides a function for writing a list of GitHub issues with metrics
to a markdown file. The metrics include the average time to first response, the
average time to close, and the average time to answer the discussions. The module
also provides functions for sorting the issues by time to first response.

Functions:
    write_to_markdown(
        issues_with_metrics: Union[List[IssueWithMetrics], None],
        average_time_to_first_response: Union[dict[str, timedelta], None],
        average_time_to_close: Union[dict[str, timedelta], None],
        average_time_to_answer: Union[dict[str, timedelta], None],
        average_time_in_labels: Union[dict, None],
        num_issues_opened: Union[int, None],
        num_issues_closed: Union[int, None],
        num_mentor_count: Union[int, None],
        labels: List[str],
        search_query: str,
        hide_label_metrics: bool,
        hide_items_closed_count: bool,
        non_mentioning_links: bool,
        report_title: str,
        output_file: str,
    ) -> None:
        Write the issues with metrics to a markdown file.
    get_non_hidden_columns(
        average_time_to_first_response: timedelta,
        average_time_to_close: timedelta,
        average_time_to_answer: timedelta
    ) -> List[str]:
        Get the columns that are not hidden.
    sort_issues(
        issues: List[IssueWithMetrics],
        sort_by: str | None,
        sort_order: str
    ) -> List[IssueWithMetrics]:
        Sort issues by the specified field.
    group_issues(
        issues: List[IssueWithMetrics],
        group_by: str | None
    ) -> dict[str, List[IssueWithMetrics]]:
        Group issues by the specified field.
"""

from datetime import timedelta
from typing import Dict, List, Union

from classes import IssueWithMetrics
from config import get_env_vars


def get_non_hidden_columns(labels) -> List[str]:
    """
    Get a list of the columns that are not hidden.

    Args:
        labels (List[str]): A list of the labels that are used in the issues.

    Returns:
        List[str]: A list of the columns that are not hidden.

    """
    columns = ["Title", "URL"]

    env_vars = get_env_vars()

    # Find the number of columns and which are to be hidden
    hide_assignee = env_vars.hide_assignee
    if not hide_assignee:
        columns.append("Assignee")

    hide_author = env_vars.hide_author
    if not hide_author:
        columns.append("Author")

    hide_time_to_first_response = env_vars.hide_time_to_first_response
    if not hide_time_to_first_response:
        columns.append("Time to first response")

    hide_time_to_close = env_vars.hide_time_to_close
    if not hide_time_to_close:
        columns.append("Time to close")

    hide_time_to_answer = env_vars.hide_time_to_answer
    if not hide_time_to_answer:
        columns.append("Time to answer")

    enable_time_in_draft = env_vars.draft_pr_tracking
    if enable_time_in_draft:
        columns.append("Time in draft")

    hide_label_metrics = env_vars.hide_label_metrics
    if not hide_label_metrics and labels:
        for label in labels:
            columns.append(f"Time spent in {label}")
    hide_created_at = env_vars.hide_created_at
    if not hide_created_at:
        columns.append("Created At")

    hide_status = env_vars.hide_status
    if not hide_status:
        columns.append("Status")

    hide_pr_statistics = env_vars.hide_pr_statistics
    if not hide_pr_statistics:
        columns.append("PR Comments")

    return columns


def sort_issues(
    issues: List[IssueWithMetrics], sort_by: str | None, sort_order: str
) -> List[IssueWithMetrics]:
    """Sort issues by the specified field.

    Args:
        issues (List[IssueWithMetrics]): List of issues to sort.
        sort_by (str | None): Field to sort by (e.g., 'time_to_close', 'time_to_first_response').
        sort_order (str): Sort order, either 'asc' for ascending or 'desc' for descending.

    Returns:
        List[IssueWithMetrics]: Sorted list of issues.
    """
    none_issues: List[IssueWithMetrics] = []

    # Sort with None values at the end, regardless of sort order
    non_none_issues: List[IssueWithMetrics] = []

    reverse = sort_order == "desc"
    if not sort_by or not issues:
        return issues

    if sort_by not in valid_fields:
        return issues

    return sorted_non_none + none_issues

    sorted_non_none = sorted(
        non_none_issues,
        key=lambda issue: getattr(issue, sort_by),
        reverse=reverse,
    )

    # Map of valid sort fields
    valid_fields = {
        "time_to_close",
        "time_to_first_response",
        "time_to_answer",
        "time_in_draft",
        "created_at",
    }

    for issue in issues:
        value = getattr(issue, sort_by, None)
        if value is None:
            none_issues.append(issue)
        else:
            non_none_issues.append(issue)


def group_issues(
    issues: List[IssueWithMetrics], group_by: str | None
) -> Dict[str, List[IssueWithMetrics]]:
    """Group issues by the specified field.

    Args:
        issues (List[IssueWithMetrics]): List of issues to group.
        group_by (str | None): Field to group by (e.g., 'author', 'assignee').

    Returns:
        Dict[str, List[IssueWithMetrics]]: Dictionary of grouped issues.
    """
    if not group_by or not issues:
        return {"": issues}

    # Map of valid group fields
    valid_fields = {"author", "assignee"}

    if group_by not in valid_fields:
        return {"": issues}

    grouped: Dict[str, List[IssueWithMetrics]] = {}
    for issue in issues:
        if group_by == "author":
            key = issue.author or "Unknown"
        elif group_by == "assignee":
            # Use the first assignee or "Unassigned"
            key = issue.assignees[0] if issue.assignees else "Unassigned"
        else:
            key = "Unknown"

        if key not in grouped:
            grouped[key] = []
        grouped[key].append(issue)

    return grouped


def write_to_markdown(issues_with_metrics: Union[List[IssueWithMetrics],
    None], average_time_to_first_response: Union[dict[str, timedelta], None
    ], average_time_to_close: Union[dict[str, timedelta], None],
    average_time_to_answer: Union[dict[str, timedelta], None],
    average_time_in_draft: Union[dict[str, timedelta], None],
    average_time_in_labels: Union[dict, None], stats_pr_comments: Union[
    dict[str, float], None], num_issues_opened: Union[int, None],
    num_issues_closed: Union[int, None], num_mentor_count: Union[int, None],
    labels=None, search_query=None, hide_label_metrics=False,
    hide_items_closed_count=False, enable_mentor_count=False,
    non_mentioning_links=False, report_title='', output_file='', ghe=''
    ) ->None:
    """Write the issues with metrics to a markdown file.

    Args:
        issues_with_metrics (IssueWithMetrics): A list of GitHub issues with metrics
        average_time_to_first_response (datetime.timedelta): The average time to first
            response for the issues.
        average_time_to_close (datetime.timedelta): The average time to close for the issues.
        average_time_to_answer (datetime.timedelta): The average time to answer the discussions.
        average_time_in_draft (datetime.timedelta): The average time spent in draft for the issues.
        average_time_in_labels (dict): A dictionary containing the average time spent in each label.
        file (file object, optional): The file object to write to. If not provided,
            a file named "issue_metrics.md" will be created.
        num_issues_opened (int): The Number of items that remain opened.
        num_issues_closed (int): The number of issues that were closed.
        num_mentor_count (int): The number of very active commentors.
        labels (List[str]): A list of the labels that are used in the issues.
        search_query (str): The search query used to find the issues.
        hide_label_metrics (bool): Represents whether the user has chosen to hide label
            metrics in the output
        hide_items_closed_count (bool): Represents whether the user has chosen to hide
            the number of items closed
        non_mentioning_links (bool): Represents whether links do not cause a notification
            in the destination repository
        report_title (str): The title of the report
        output_file (str): The name of the file to write the report to
        ghe (str): the GitHub Enterprise endpoint

    Returns:
        None.

    """
    # Get environment variables
    env_vars = get_env_vars()
    
    # Open the output file
    with open(output_file, 'w') as file:
        # Write report title if provided
        if report_title:
            file.write(f"# {report_title}\n\n")
        
        # Write search query if provided
        if search_query:
            file.write(f"**Search Query:** {search_query}\n\n")
        
        # Get the non-hidden columns
        columns = get_non_hidden_columns(labels) if labels else ["Title", "URL"]
        
        # Write overall metrics tables
        write_overall_metrics_tables(
            issues_with_metrics if issues_with_metrics else [],
            average_time_to_first_response,
            average_time_to_close,
            average_time_to_answer,
            average_time_in_draft,
            average_time_in_labels,
            stats_pr_comments,
            num_issues_opened if num_issues_opened is not None else 0,
            num_issues_closed if num_issues_closed is not None else 0,
            num_mentor_count if num_mentor_count is not None else 0,
            labels if labels else [],
            columns,
            file,
            hide_label_metrics,
            hide_items_closed_count,
            enable_mentor_count,
            env_vars.hide_pr_statistics
        )
        
        # Write individual issues table if there are issues
        if issues_with_metrics:
            file.write("## Issues\n\n")
            
            # Write header row
            header = "| " + " | ".join(columns) + " |\n"
            file.write(header)
            
            # Write separator row
            separator = "| " + " | ".join(["---"] * len(columns)) + " |\n"
            file.write(separator)
            
            # Write each issue as a row
            for issue in issues_with_metrics:
                row_values = []
                for col in columns:
                    if col == "Title":
                        # Format title with link
                        if non_mentioning_links:
                            row_values.append(f"[{issue.title}]({issue.url})")
                        else:
                            row_values.append(f"[{issue.title}]({issue.url})")
                    elif col == "URL":
                        if non_mentioning_links:
                            row_values.append(issue.url)
                        else:
                            row_values.append(issue.url)
                    elif col == "Assignee":
                        assignees = getattr(issue, 'assignees', [])
                        row_values.append(assignees[0] if assignees else "Unassigned")
                    elif col == "Author":
                        row_values.append(getattr(issue, 'author', None) or "Unknown")
                    elif col == "Time to first response":
                        ttfr = getattr(issue, 'time_to_first_response', None)
                        row_values.append(str(ttfr) if ttfr is not None else "N/A")
                    elif col == "Time to close":
                        ttc = getattr(issue, 'time_to_close', None)
                        row_values.append(str(ttc) if ttc is not None else "N/A")
                    elif col == "Time to answer":
                        tta = getattr(issue, 'time_to_answer', None)
                        row_values.append(str(tta) if tta is not None else "N/A")
                    elif col == "Time in draft":
                        tid = getattr(issue, 'time_in_draft', None)
                        row_values.append(str(tid) if tid is not None else "N/A")
                    elif col == "Created At":
                        created = getattr(issue, 'created_at', None)
                        row_values.append(str(created) if created is not None else "N/A")
                    elif col == "Status":
                        state = getattr(issue, 'state', None)
                        row_values.append(state if state else "Unknown")
                    elif col == "PR Comments":
                        pr_comments = getattr(issue, 'pr_comments', None)
                        row_values.append(str(pr_comments) if pr_comments is not None else "N/A")
                    elif col.startswith("Time spent in "):
                        label = col.replace("Time spent in ", "")
                        issue_labels = getattr(issue, 'labels', {})
                        label_time = issue_labels.get(label) if issue_labels else None
                        row_values.append(str(label_time) if label_time is not None else "N/A")
                    else:
                        row_values.append("")
                
                file.write("| " + " | ".join(row_values) + " |\n")


def write_overall_metrics_tables(
    issues_with_metrics,
    stats_time_to_first_response,
    stats_time_to_close,
    stats_time_to_answer,
    average_time_in_draft,
    stats_time_in_labels,
    stats_pr_comments,
    num_issues_opened,
    num_issues_closed,
    num_mentor_count,
    labels,
    columns,
    file,
    hide_label_metrics,
    hide_items_closed_count=False,
    enable_mentor_count=False,
    hide_pr_statistics=True,
):
    """Write the overall metrics tables to the markdown file."""

    if (
        any(
            column in columns
            for column in [
                "Time to first response",
                "Time to close",
                "Time to answer",
                "Time in draft",
            ]
        )
        or (hide_label_metrics is False and len(labels) > 0)
        or (not hide_pr_statistics and stats_pr_comments is not None)
    ):
        file.write("| Metric | Average | Median | 90th percentile |\n")
        file.write("| --- | --- | --- | ---: |\n")
        if "Time to first response" in columns:
            if stats_time_to_first_response is not None:
                file.write(
                    f"| Time to first response "
                    f"| {stats_time_to_first_response['avg']} "
                    f"| {stats_time_to_first_response['med']} "
                    f"| {stats_time_to_first_response['90p']} |\n"
                )
            else:
                file.write("| Time to first response | None | None | None |\n")
        if "Time to close" in columns:
            if stats_time_to_close is not None:
                file.write(
                    f"| Time to close "
                    f"| {stats_time_to_close['avg']} "
                    f"| {stats_time_to_close['med']} "
                    f"| {stats_time_to_close['90p']} |\n"
                )
            else:
                file.write("| Time to close | None | None | None |\n")
        if "Time to answer" in columns:
            if stats_time_to_answer is not None:
                file.write(
                    f"| Time to answer "
                    f"| {stats_time_to_answer['avg']} "
                    f"| {stats_time_to_answer['med']} "
                    f"| {stats_time_to_answer['90p']} |\n"
                )
            else:
                file.write("| Time to answer | None | None | None |\n")
        if "Time in draft" in columns:
            if average_time_in_draft is not None:
                file.write(
                    f"| Time in draft "
                    f"| {average_time_in_draft['avg']} "
                    f"| {average_time_in_draft['med']} "
                    f"| {average_time_in_draft['90p']} |\n"
                )
            else:
                file.write("| Time in draft | None | None | None |\n")
        if labels and stats_time_in_labels:
            for label in labels:
                if (
                    f"Time spent in {label}" in columns
                    and label in stats_time_in_labels["avg"]
                ):
                    file.write(
                        f"| Time spent in {label} "
                        f"| {stats_time_in_labels['avg'][label]} "
                        f"| {stats_time_in_labels['med'][label]} "
                        f"| {stats_time_in_labels['90p'][label]} |\n"
                    )

        # Add PR comment statistics if not hidden
        if not hide_pr_statistics and stats_pr_comments is not None:
            file.write(
                f"| Number of comments per PR "
                f"| {stats_pr_comments['avg']} "
                f"| {stats_pr_comments['med']} "
                f"| {stats_pr_comments['90p']} |\n"
            )

        if "Status" in columns:  # Add logic for the 'status' column
            file.write("| Status | | | |\n")

        file.write("\n")
    # Write count stats to a separate table
    file.write("| Metric | Count |\n")
    file.write("| --- | ---: |\n")
    file.write(f"| Number of items that remain open | {num_issues_opened} |\n")
    if not hide_items_closed_count:
        file.write(f"| Number of items closed | {num_issues_closed} |\n")
    if enable_mentor_count:
        file.write(f"| Number of most active mentors | {num_mentor_count} |\n")
    file.write(f"| Total number of items created | {len(issues_with_metrics)} |\n\n")
