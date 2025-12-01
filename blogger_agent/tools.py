"""Tools for the blogger agent."""

import glob
import os


def save_blog_post_to_file(blog_post: str, filename: str) -> dict:
    """Saves the blog post to a file.

    Args:
        blog_post: The blog post content to save.
        filename: The filename to save the blog post to.

    Returns:
        A dictionary with the status of the operation.
    """
    with open(filename, "w") as f:
        f.write(blog_post)
    return {"status": "success", "message": f"Blog post saved to {filename}"}


def analyze_codebase(directory: str) -> dict:
    """Analyzes the codebase in the given directory.

    Args:
        directory: The directory path to analyze.

    Returns:
        A dictionary containing the codebase context.
    """
    files = glob.glob(os.path.join(directory, "**"), recursive=True)
    codebase_context = ""
    for file in files:
        if os.path.isfile(file):
            codebase_context += f"\n\n--- **{file}** ---\n"
            try:
                with open(file, "r", encoding="utf-8") as f:
                    codebase_context += f.read()
            except UnicodeDecodeError:
                try:
                    with open(file, "r", encoding="latin-1") as f:
                        codebase_context += f.read()
                except Exception:
                    codebase_context += "[Binary or unreadable file]"
    return {"codebase_context": codebase_context}
