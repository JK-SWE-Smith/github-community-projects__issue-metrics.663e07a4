"""A module to search for issues in a GitHub repository."""

import sys
from time import sleep
from typing import List

import github3
import github3.structs


def search_issues(search_query: str, github_connection: github3.GitHub,
    owners_and_repositories: List[dict], rate_limit_bypass: bool=False) -> List[
    github3.search.IssueSearchResult]:
    """
    Searches for issues/prs/discussions in a GitHub repository that match
    the given search query and handles errors related to GitHub API responses.

    Args:
        search_query (str): The search query to use for finding issues/prs/discussions.
        github_connection (github3.GitHub): A connection to the GitHub API.
        owners_and_repositories (List[dict]): A list of dictionaries containing
            the owner and repository names.
        rate_limit_bypass (bool, optional): A flag to bypass the rate limit to be used
            when working with GitHub server that has rate limiting turned off. Defaults to False.

    Returns:
        List[github3.search.IssueSearchResult]: A list of issues that match the search query.
    """
    results = []
    
    # If owners_and_repositories is not provided, get them from the search query
    if not owners_and_repositories:
        owners_and_repositories = get_owners_and_repositories(search_query)
    
    # Perform the search
    while True:
        try:
            search_result = github_connection.search_issues(search_query)
            break
        except github3.exceptions.RateLimitExceeded as e:
            if rate_limit_bypass:
                raise
            # Wait for rate limit to reset
            reset_time = github_connection.rate_limit()['resources']['search']['reset']
            sleep_time = max(0, reset_time - int(time.time())) + 1
            print(f"Rate limit exceeded. Waiting {sleep_time} seconds...")
            sleep(sleep_time)
        except github3.exceptions.GitHubError as e:
            print_error_messages(e)
            raise
    
    # Process the search results
    for issue in search_result:
        # Check if the issue belongs to one of the specified owners/repositories
        for repo_info in owners_and_repositories:
            owner = repo_info.get("owner", "")
            repository = repo_info.get("repository", "")
            
            # If repository is specified, check both owner and repository
            if repository:
                if issue.repository.owner.login == owner and issue.repository.name == repository:
                    results.append(issue)
                    break
            # If only owner is specified, check just the owner
            elif owner:
                if issue.repository.owner.login == owner:
                    results.append(issue)
                    break
    
    return results


def print_error_messages(error: github3.exceptions):
    """Prints the error messages from the GitHub API response.

    Args:
        Error (github3.exceptions): The error object from the GitHub API response.

    """
    if hasattr(error, "errors"):
        for e in error.errors:
            print(f"Error: {e.get('message')}")


def get_owners_and_repositories(
    search_query: str,
) -> List[dict]:
    """Get the owners and repositories from the search query.

    Args:
        search_query (str): The search query used to search for issues.

    Returns:
        List[dict]: A list of dictionaries of owners and repositories.

    """
    search_query_split = search_query.split(" ")
    results_list = []
    for item in search_query_split:
        result = {}
        if "repo:" in item and "/" in item:
            result["owner"] = item.split(":")[1].split("/")[0]
            result["repository"] = item.split(":")[1].split("/")[1]
        if "org:" in item or "owner:" in item or "user:" in item:
            result["owner"] = item.split(":")[1]
        if "user:" in item:
            result["owner"] = item.split(":")[1]
        if "owner:" in item:
            result["owner"] = item.split(":")[1]
        if result:
            results_list.append(result)

    return results_list
