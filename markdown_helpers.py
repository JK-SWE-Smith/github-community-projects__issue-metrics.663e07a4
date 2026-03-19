"""Helper functions for working with markdown files."""


def markdown_too_large_for_issue_body(file_path: str, max_char_count: int) -> bool:
    """
    Check if the markdown file is too large to fit into a github issue.

    Inputs:
    file_path: str - the path to the markdown file to check
    max_char_count: int - the maximum number of characters allowed in a github issue body

    Returns:
    bool - True if the file is too large, False otherwise

    """
    with open(file_path, "r", encoding="utf-8") as file:
        file_contents = file.read()
        return len(file_contents) > max_char_count


def split_markdown_file(file_path: str, max_char_count: int) -> None:
    """
    Split the markdown file into smaller files.

    Inputs:
    file_path: str - the path to the markdown file to split
    max_char_count: int - the maximum number of characters allowed before splitting markdown file

    """
    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()
    
    # If file is small enough, no need to split
    if len(content) <= max_char_count:
        return
    
    # Split content into lines
    lines = content.split('\n')
    
    current_chunk = []
    current_size = 0
    part_number = 1
    
    # Get the base path for output files
    base_path = file_path.rsplit('.', 1)[0]  # Remove extension
    extension = file_path.rsplit('.', 1)[1] if '.' in file_path else 'md'
    
    for line in lines:
        line_size = len(line) + 1  # +1 for newline character
        
        # Check if adding this line would exceed the limit
        if current_size + line_size > max_char_count and current_chunk:
            # Check if this is a header line (potential good split point)
            # If current chunk is not empty and line is a header, split here
            if line.startswith('#') and len(current_chunk) > 1:
                # Write current chunk to file before starting new one
                chunk_content = '\n'.join(current_chunk)
                output_path = f"{base_path}_{part_number}.{extension}"
                with open(output_path, "w", encoding="utf-8") as out_file:
                    out_file.write(chunk_content)
                
                part_number += 1
                current_chunk = [line]
                current_size = line_size
            elif current_size > 0:
                # No good split point, just add the line
                current_chunk.append(line)
                current_size += line_size
                
                # Force split if we exceed max by a significant amount
                if current_size > max_char_count * 1.1:
                    chunk_content = '\n'.join(current_chunk)
                    output_path = f"{base_path}_{part_number}.{extension}"
                    with open(output_path, "w", encoding="utf-8") as out_file:
                        out_file.write(chunk_content)
                    
                    part_number += 1
                    current_chunk = []
                    current_size = 0
        else:
            current_chunk.append(line)
            current_size += line_size
    
    # Write any remaining content to the last file
    if current_chunk:
        chunk_content = '\n'.join(current_chunk)
        output_path = f"{base_path}_{part_number}.{extension}"
        with open(output_path, "w", encoding="utf-8") as out_file:
            out_file.write(chunk_content)
