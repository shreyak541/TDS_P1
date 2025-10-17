"""
Sample task templates for testing the LLM Code Deployment system.
"""

SAMPLE_TASKS = {
    "sum-of-sales": {
        "brief": "Create a single-page site that fetches data.csv from attachments, sums its sales column, sets the title to 'Sales Summary {seed}', displays the total inside #total-sales, and loads Bootstrap 5 from jsdelivr.",
        "attachments": [
            {
                "name": "data.csv",
                "url": "data:text/csv;base64,UHJvZHVjdCxTYWxlcwpBcHBsZXMsNTAKQmFuYW5hcywzMApDaGVycmllcywyMAo="  # Product,Sales\nApples,50\nBananas,30\nCherries,20
            }
        ],
        "checks": [
            "Repo has MIT license",
            "README.md is professional",
            "Page displays correct title with seed",
            "Page displays total sales of 100 in #total-sales",
            "Page loads Bootstrap 5 from jsdelivr"
        ],
        "round2": {
            "brief": "Add a Bootstrap table #product-sales that lists each product with its total sales and keeps #total-sales accurate after render.",
            "checks": [
                "Table #product-sales exists with product data",
                "Total sales calculation remains accurate"
            ]
        }
    },
    
    "markdown-to-html": {
        "brief": "Create a static page that converts input.md from attachments to HTML with marked.js, renders it inside #markdown-output, and loads highlight.js for code blocks.",
        "attachments": [
            {
                "name": "input.md",
                "url": "data:text/markdown;base64,IyBTYW1wbGUgTWFya2Rvd24KClRoaXMgaXMgYSAqKnNhbXBsZSoqIG1hcmtkb3duIGZpbGUuCgpgYGBqYXZhc2NyaXB0CmNvbnNvbGUubG9nKCJIZWxsbyBXb3JsZCIpOwo="  # Sample markdown content
            }
        ],
        "checks": [
            "Repo has MIT license",
            "README.md is professional", 
            "Page loads marked.js library",
            "Page loads highlight.js library",
            "Markdown is rendered in #markdown-output"
        ],
        "round2": {
            "brief": "Add tabs #markdown-tabs that switch between rendered HTML and original Markdown source.",
            "checks": [
                "Tabs #markdown-tabs exist with at least 2 buttons",
                "Original markdown visible in #markdown-source"
            ]
        }
    },
    
    "github-user-info": {
        "brief": "Create a Bootstrap page with form that fetches GitHub username and displays account creation date in YYYY-MM-DD UTC inside #github-created-at.",
        "attachments": [],
        "checks": [
            "Repo has MIT license",
            "README.md is professional",
            "Form exists for GitHub username input",
            "Account creation date displayed in #github-created-at",
            "Uses GitHub API to fetch user data"
        ],
        "round2": {
            "brief": "Show account age in whole years inside #github-account-age alongside the creation date.",
            "checks": [
                "Account age displayed in #github-account-age",
                "Age shown in years format"
            ]
        }
    }
}