"""
Command-line interface for LLM Code Deployment system.
"""

import click
import json
import requests
from templates.sample_tasks import SAMPLE_TASKS

@click.group()
def cli():
    """LLM Code Deployment CLI tool."""
    pass

@cli.command()
@click.option('--host', default='localhost', help='Server host')
@click.option('--port', default=8000, help='Server port')
def health(host, port):
    """Check server health."""
    try:
        url = f"http://{host}:{port}/health"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            click.echo(f"✓ Server is healthy: {data}")
        else:
            click.echo(f"✗ Server returned status {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        click.echo(f"✗ Could not connect to server at {host}:{port}")
    except Exception as e:
        click.echo(f"✗ Error checking health: {e}")

@cli.command()
@click.option('--host', default='localhost', help='Server host')
@click.option('--port', default=8000, help='Server port')
@click.option('--task', type=click.Choice(list(SAMPLE_TASKS.keys())), required=True, help='Task to test')
@click.option('--email', required=True, help='Email address')
@click.option('--secret', required=True, help='Secret key')
def test_task(host, port, task, email, secret):
    """Test a sample task."""
    try:
        url = f"http://{host}:{port}/api/deploy"
        
        task_data = SAMPLE_TASKS[task].copy()
        
        # Create request payload
        payload = {
            "email": email,
            "secret": secret,
            "task": f"{task}-test-{int(time.time())}",
            "round": 1,
            "nonce": f"test-nonce-{int(time.time())}",
            "brief": task_data["brief"],
            "checks": task_data["checks"],
            "evaluation_url": "https://httpbin.org/post",  # Test endpoint
            "attachments": task_data.get("attachments", [])
        }
        
        click.echo(f"Sending task '{task}' to {url}...")
        click.echo(f"Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(
            url, 
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            click.echo("✓ Task submitted successfully!")
            click.echo(f"Response: {json.dumps(data, indent=2)}")
        else:
            click.echo(f"✗ Task failed with status {response.status_code}")
            click.echo(f"Response: {response.text}")
            
    except Exception as e:
        click.echo(f"✗ Error testing task: {e}")

@cli.command()
@click.option('--file', type=click.File('r'), help='JSON file with custom task')
@click.option('--host', default='localhost', help='Server host')
@click.option('--port', default=8000, help='Server port')
def submit(file, host, port):
    """Submit a custom task from JSON file."""
    try:
        if not file:
            click.echo("Please provide a JSON file with --file option")
            return
        
        payload = json.load(file)
        
        url = f"http://{host}:{port}/api/deploy"
        
        click.echo(f"Submitting custom task to {url}...")
        
        response = requests.post(
            url,
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            click.echo("✓ Task submitted successfully!")
            click.echo(f"Response: {json.dumps(data, indent=2)}")
        else:
            click.echo(f"✗ Task failed with status {response.status_code}")
            click.echo(f"Response: {response.text}")
            
    except Exception as e:
        click.echo(f"✗ Error submitting task: {e}")

@cli.command()
def sample():
    """Show sample task templates."""
    click.echo("Available sample tasks:")
    for task_id, task_data in SAMPLE_TASKS.items():
        click.echo(f"\n{task_id}:")
        click.echo(f"  Brief: {task_data['brief']}")
        click.echo(f"  Checks: {len(task_data['checks'])} evaluation criteria")
        if task_data.get('attachments'):
            click.echo(f"  Attachments: {len(task_data['attachments'])} files")

if __name__ == '__main__':
    import time
    cli()