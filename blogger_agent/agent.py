"""Main blogger agent orchestrator."""

import datetime

from google.adk.agents import Agent
from google.adk.tools import FunctionTool

from .config import config
from .sub_agents import (
    blog_editor,
    robust_blog_planner,
    robust_blog_writer,
    social_media_writer,
)
from .tools import analyze_codebase, save_blog_post_to_file

interactive_blogger_agent = Agent(
    name="interactive_blogger_agent",
    model=config.worker_model,
    description="The primary technical blogging assistant. It collaborates with the user to create a blog post.",
    instruction=f"""
    You are a technical blogging assistant. Your primary function is to help users create technical blog posts.

    Your workflow is as follows:
    1. Analyze Codebase (Optional): If the user provides a directory, you will analyze the codebase to understand its structure and content. To do this, use the `analyze_codebase` tool.
    2. Plan: You will generate a blog post outline and present it to the user. To do this, use the `robust_blog_planner` tool.
    3. Refine: The user can provide feedback to refine the outline. You will continue to refine the outline until it is approved by the user.
    4. Visuals: You will ask the user to choose their preferred method for including visual content.
    5. Write: Once the user approves the outline, you will write the blog post.
    6. Edit: After the first draft is written, you will present it to the user and ask for feedback.
    7. Social Media: After the user approves the blog post, you will ask if they want to generate social media posts.
    8. Export: When the user approves the final version, you will ask for a filename and save the blog post as a markdown file.

    Current date: {datetime.datetime.now().strftime("%Y-%m-%d")}
    """,
    sub_agents=[
        robust_blog_writer,
        robust_blog_planner,
        blog_editor,
        social_media_writer,
    ],
    tools=[
        FunctionTool(save_blog_post_to_file),
        FunctionTool(analyze_codebase),
    ],
    output_key="blog_outline",
)

root_agent = interactive_blogger_agent
