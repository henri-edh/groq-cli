import os
import re
import sys
import subprocess
from datetime import datetime

from dotenv import load_dotenv
from pocketgroq import GroqProvider
from pocketgroq.web_tool import WebTool, log_debug


def main():
    """
    Main function to handle user queries and commands.
    """
    load_environment_variables()
    groq = GroqProvider()
    web_tool = WebTool(num_results=5, max_tokens=4096)
    query = get_user_query()
    process_query(groq, web_tool, query)

def load_environment_variables():
    """
    Load environment variables from a .env file.
    """
    load_dotenv()
    if 'GROQ_API_KEY' not in os.environ:
        print("Error: GROQ_API_KEY not found in environment variables.")
        sys.exit(1)

def get_user_query():
    """
    Get the user query from command line arguments or prompt.
    
    Returns:
        str: The user query.
    """
    if len(sys.argv) < 2:
        return input("Enter your query: ").strip().replace(', ', '')
    return ' '.join(sys.argv[1:]).strip().replace(', ', '')

def process_query(groq, web_tool, query):
    """
    Process the user query.
    
    Args:
        groq (GroqProvider): The GroqProvider instance.
        web_tool (WebTool): The WebTool instance.
        query (str): The user query.
    """
    if query.lower().startswith("run ") or query.startswith("!!"):
        handle_run_command(groq, query)
    else:
        handle_regular_query(groq, web_tool, query)

def handle_run_command(groq, query):
    """
    Handle commands prefixed with 'run ' or '!!'.
    
    Args:
        groq (GroqProvider): The GroqProvider instance.
        query (str): The user query.
    """
    if query.startswith("!!"):
        command_query = query[2:].strip()
    else:
        command_query = query[4:].strip()
    
    try:
        prompt = f"Generate a Windows command line command to {command_query}. Respond with ONLY the command, no explanation or additional text."
        response = groq.generate(prompt, max_tokens=100, model="llama3-70b-8192", temperature=0.0)
        command = process_content(extract_human_readable_content(response))
        
        print(f"\n{os.getcwd()}> {command}")
        
        try:
            subprocess.run(command, shell=True, check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error executing command: {e}")
    except Exception as e:
        print(f"Error generating command: {e}")

def handle_regular_query(groq, web_tool, query):
    """
    Handle regular user queries by performing a web search and generating a response.
    
    Args:
        groq (GroqProvider): The GroqProvider instance.
        web_tool (WebTool): The WebTool instance.
        query (str): The user query.
    """
    log_debug(f"Handling regular query: {query}")
    try:
        # Perform initial web search
        search_results = web_tool.search(query)
        
        if not search_results:
            log_debug("No search results found. Generating response based on query alone.")
            response = groq.generate(f"Please provide a response to the query: '{query}'. If you don't have specific information, please state that clearly and provide any general information or suggestions that might be helpful.", max_tokens=4096, model="llama3-70b-8192", temperature=0.0)
            print(f"\n{os.getcwd()}> {process_content(extract_human_readable_content(response))}")
            return

        context = prepare_context(search_results)
        log_debug(f"Prepared context from {len(search_results)} search results.")

        # Fetch content from the top search results
        all_content = ""
        for result in search_results[:3]:  # Limit to top 3 results
            log_debug(f"Fetching content from: {result['url']}")
            try:
                content = web_tool.get_web_content(result['url'])
                if content:
                    all_content += f"\nContent from {result['url']}:\n{content[:2000]}\n"  # Limit content to 2000 characters per URL
                else:
                    log_debug(f"No content retrieved from {result['url']}")
            except Exception as e:
                log_debug(f"Error retrieving content from {result['url']}: {str(e)}")

        if not all_content:
            log_debug("Warning: No web content could be retrieved. Generating response based on search results alone.")

        # Generate a response based on the fetched content
        current_date = datetime.now().strftime("%Y-%m-%d")
        prompt = f"""Based on the following information and web content, provide a comprehensive and detailed answer to the query: "{query}"
        Today's date is {current_date}. If the information is time-sensitive, please consider this.
        
        Search Results:
        {context}
        
        Web Content:
        {all_content}
        
        Please provide a detailed and informative response, including any relevant facts, figures, or additional context you can infer from the provided information. If the information is limited or not directly related to the query, please state that clearly and provide the best possible answer or suggestions based on what is available."""

        log_debug("Generating response using Groq")
        response = groq.generate(prompt, max_tokens=4096, model="llama3-70b-8192", temperature=0.0)
        
        # Print the final response
        print(f"\n{os.getcwd()}> {process_content(extract_human_readable_content(response))}")
    except Exception as e:
        print(f"Error handling regular query: {e}")

def prepare_context(search_results):
    """
    Prepare context from search results for generating a response.
    
    Args:
        search_results (list): List of search results.
    
    Returns:
        str: Prepared context string.
    """
    context = ""
    for result in search_results:
        context += f"Title: {result['title']}\n"
        context += f"URL: {result['url']}\n"
        context += f"Description: {result['description']}\n\n"
    return context

def extract_human_readable_content(response) -> str:
    """
    Extract human-readable content from the response.
    
    Args:
        response: The response object.
    
    Returns:
        str: Extracted content.
    """
    if isinstance(response, str):
        return response
    if hasattr(response, 'choices') and response.choices:
        return response.choices[0].message.content
    return "Unexpected response format or no content available."

def process_content(content: str) -> str:
    """
    Process the content by removing unwanted characters.
    
    Args:
        content (str): The content to process.
    
    Returns:
        str: Processed content.
    """
    return content.replace('`', '').strip()

if __name__=="__main__":
    main()
