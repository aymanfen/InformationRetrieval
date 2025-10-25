import os
import re
import json
from datetime import datetime

def parse_log_file(file_path):
    structured_logs = []
    current_entry = {}

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
        for line in file:
            line = line.strip()

            # Parse metadata (key-value pairs)
            if ':' in line and not line.startswith('========='):
                key, value = line.split(':', 1)
                current_entry[key.strip()] = value.strip()

            # Parse section headers
            elif line.startswith('========='):
                match = re.match(
                    r'========= (Started|Finished) (.+?) \(results: (\d+), elapsed: (\d+) secs\) \(at (.+?)\) =========',
                    line
                )
                if match:
                    status, task, results, elapsed, timestamp = match.groups()
                    timestamp = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S.%f')
                    current_entry.setdefault('sections', []).append({
                        'status': status,
                        'task': task,
                        'results': int(results),
                        'elapsed': int(elapsed),
                        'timestamp': timestamp.isoformat()
                    })

            # Parse command execution
            elif "'bash'" in line:
                match = re.match(
                    r"'(.*?)' in dir (.*?) \(timeout (\d+) secs\)",
                    line
                )
                if match:
                    command, directory, timeout = match.groups()
                    current_entry.setdefault('commands', []).append({
                        'command': command,
                        'directory': directory,
                        'timeout': int(timeout)
                    })

    structured_logs.append(current_entry)
    return structured_logs

def process_directory(source_dir, target_dir):
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)

    for filename in os.listdir(source_dir):
        if filename.endswith('.txt'):
            source_path = os.path.join(source_dir, filename)
            target_path = os.path.join(target_dir, f'processed_{filename}.json')

            structured_logs = parse_log_file(source_path)

            with open(target_path, 'w', encoding='utf-8') as f:
                json.dump(structured_logs, f, indent=2)

            print(f'Processed: {target_path}')

# Example usage
source_directory = './logs'  # Replace with your source directory
target_directory = './logs/processed'  # Replace with your target directory
process_directory(source_directory, target_directory)
