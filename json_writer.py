"""A module for writing GitHub issue metrics to a json file.

Functions:
    write_to_json(
        issues_with_metrics: Union[List[IssueWithMetrics], None],
        stats_time_to_first_response: Union[dict[str, timedelta], None],
        stats_time_to_close: Union[dict[str, timedelta], None],
        stats_time_to_answer: Union[dict[str, timedelta], None],
        stats_time_in_draft: Union[dict[str, timedelta], None],
        stats_time_in_labels: Union[dict[str, dict[str, timedelta]], None],
        num_issues_opened: Union[int, None],
        num_issues_closed: Union[int, None],
        num_mentor_count: Union[int, None],
        search_query: str,
        output_file: str,
    ) -> str:
        Write the issues with metrics to a json file.

"""

import json
import os
from datetime import timedelta
from typing import Any, Dict, List, Union

from classes import IssueWithMetrics


def write_to_json(issues_with_metrics: Union[List[IssueWithMetrics], None],
    stats_time_to_first_response: Union[dict[str, timedelta], None],
    stats_time_to_close: Union[dict[str, timedelta], None],
    stats_time_to_answer: Union[dict[str, timedelta], None],
    stats_time_in_draft: Union[dict[str, timedelta], None],
    stats_time_in_labels: Union[dict[str, dict[str, timedelta]], None],
    stats_pr_comments: Union[Dict[str, float], None], num_issues_opened:
    Union[int, None], num_issues_closed: Union[int, None], num_mentor_count:
    Union[int, None], search_query: str, output_file: str) ->str:
    """
    Write the issues with metrics to a JSON file called issue_metrics.json.

    json structure is like following
    {
        "average_time_to_first_response": "None",
        "average_time_to_close": "None",
        "average_time_to_answer": "None",
        "average_time_in_draft": "None",
        "average_time_in_labels": {},
        "median_time_to_first_response": "None",
        "median_time_to_close": "None",
        "median_time_to_answer": "None",
        "median_time_in_draft": "None",
        "median_time_in_labels": {},
        "90_percentile_time_to_first_response": "None",
        "90_percentile_time_to_close": "None",
        "90_percentile_time_to_answer": "None",
        "90_percentile_time_in_draft": "None",
        "90_percentile_time_in_labels": {},
        "num_items_opened": 2,
        "num_items_closed": 0,
        "num_mentor_count": 5,
        "total_item_count": 2,
        "issues": [
            {
                "title": "Issue 1",
                "html_url": "https://github.com/owner/repo/issues/1",
                "author": "alice",
                "time_to_first_response": "None",
                "time_to_close": "None",
                "time_to_answer": "None",
                "time_in_draft": "None",
                "label_metrics": {}
            },
            {
                "title": "Issue 2",
                "html_url": "https://github.com/owner/repo/issues/2",
                "author": "bob",
                "time_to_first_response": "None",
                "time_to_close": "None",
                "time_to_answer": "None",
                "time_in_draft": "None",
                "label_metrics": {}
            }
        ],
        "search_query": "is:issue repo:owner/repo"
    }

    """
    
    def timedelta_to_str(value: Union[timedelta, None]) -> str:
        """Convert a timedelta to a string representation."""
        if value is None:
            return "None"
        return str(value)
    
    def extract_stat_value(stats: Union[dict[str, timedelta], None], key: str) -> str:
        """Extract a value from a stats dictionary by key."""
        if stats is None or key not in stats:
            return "None"
        return timedelta_to_str(stats[key])
    
    def extract_label_stats(label_stats: Union[dict[str, dict[str, timedelta]], None]) -> dict:
        """Extract label statistics into the expected format."""
        if label_stats is None:
            return {}
        
        result = {}
        for label, stats in label_stats.items():
            label_result = {
                "average": extract_stat_value(stats, "average"),
                "median": extract_stat_value(stats, "median"),
                "90_percentile": extract_stat_value(stats, "90_percentile")
            }
            result[label] = label_result
        return result
    
    def issue_to_dict(issue: IssueWithMetrics) -> dict:
        """Convert an IssueWithMetrics object to a dictionary."""
        return {
            "title": issue.title,
            "html_url": issue.html_url,
            "author": issue.author,
            "time_to_first_response": timedelta_to_str(issue.time_to_first_response),
            "time_to_close": timedelta_to_str(issue.time_to_close),
            "time_to_answer": timedelta_to_str(issue.time_to_answer),
            "time_in_draft": timedelta_to_str(issue.time_in_draft),
            "label_metrics": extract_label_stats(issue.label_metrics) if hasattr(issue, 'label_metrics') else {}
        }
    
    # Build the output dictionary
    output_data = {
        "average_time_to_first_response": extract_stat_value(stats_time_to_first_response, "average"),
        "average_time_to_close": extract_stat_value(stats_time_to_close, "average"),
        "average_time_to_answer": extract_stat_value(stats_time_to_answer, "average"),
        "average_time_in_draft": extract_stat_value(stats_time_in_draft, "average"),
        "average_time_in_labels": extract_label_stats(stats_time_in_labels) if stats_time_in_labels else {},
        "median_time_to_first_response": extract_stat_value(stats_time_to_first_response, "median"),
        "median_time_to_close": extract_stat_value(stats_time_to_close, "median"),
        "median_time_to_answer": extract_stat_value(stats_time_to_answer, "median"),
        "median_time_in_draft": extract_stat_value(stats_time_in_draft, "median"),
        "median_time_in_labels": extract_label_stats(stats_time_in_labels) if stats_time_in_labels else {},
        "90_percentile_time_to_first_response": extract_stat_value(stats_time_to_first_response, "90_percentile"),
        "90_percentile_time_to_close": extract_stat_value(stats_time_to_close, "90_percentile"),
        "90_percentile_time_to_answer": extract_stat_value(stats_time_to_answer, "90_percentile"),
        "90_percentile_time_in_draft": extract_stat_value(stats_time_in_draft, "90_percentile"),
        "90_percentile_time_in_labels": extract_label_stats(stats_time_in_labels) if stats_time_in_labels else {},
        "num_items_opened": num_issues_opened if num_issues_opened is not None else 0,
        "num_items_closed": num_issues_closed if num_issues_closed is not None else 0,
        "num_mentor_count": num_mentor_count if num_mentor_count is not None else 0,
        "total_item_count": len(issues_with_metrics) if issues_with_metrics else 0,
        "issues": [issue_to_dict(issue) for issue in issues_with_metrics] if issues_with_metrics else [],
        "search_query": search_query
    }
    
    # Write to JSON file
    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=4)
    
    return output_file
