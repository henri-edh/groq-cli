import os
import re
import sys
import subprocess
from datetime import datetime

from dotenv import load_dotenv
from pocketgroq import GroqProvider
from pocketgroq.web_tool import WebTool, log_debug
from cli import load_environment_variables, get_user_query, process_query

def main():
    """
    Main function to handle user queries and commands.
    """
    load_environment_variables()
    groq = GroqProvider()
    web_tool = WebTool(num_results=5, max_tokens=4096)
    query = get_user_query()
    process_query(groq, web_tool, query)
