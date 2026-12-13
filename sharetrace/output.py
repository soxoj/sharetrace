import csv
import json
import sys
from typing import Any, Dict, List

class Colors:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    RESET = '\033[0m'
    
    GRADIENT_1 = '\033[38;5;52m'
    GRADIENT_2 = '\033[38;5;88m'
    GRADIENT_3 = '\033[38;5;124m'
    GRADIENT_4 = '\033[38;5;160m'
    GRADIENT_5 = '\033[38;5;196m'

if not sys.stdout.isatty():
    Colors.CYAN = ''
    Colors.GREEN = ''
    Colors.YELLOW = ''
    Colors.RED = ''
    Colors.BOLD = ''
    Colors.DIM = ''
    Colors.RESET = ''
    Colors.GRADIENT_1 = ''
    Colors.GRADIENT_2 = ''
    Colors.GRADIENT_3 = ''
    Colors.GRADIENT_4 = ''
    Colors.GRADIENT_5 = ''

PLATFORM_NAMES = {
    'tiktok': 'TikTok',
    'chatgpt': 'ChatGPT',
    'discord': 'Discord',
    'instagram': 'Instagram',
    'microsoft': 'Microsoft',
    'perplexity': 'Perplexity',
    'pinterest': 'Pinterest',
    'reddit': 'Reddit',
    'substack': 'Substack',
    'telegram': 'Telegram',
    'twitter': 'X (Twitter)',
    'suno': 'Suno',
    'claude': 'Claude',
    'gdoc': 'Google Docs',
    'github': 'GitHub',
    'gitlab': 'GitLab',
    'huggingface': 'Hugging Face',
    'linkedin': 'LinkedIn',
    'notion': 'Notion',
    'youtube': 'YouTube',
}

FIELD_LABELS = {
    'user_id': 'User ID',
    'username': 'Username',
    'name': 'Name',
    'email': 'Email',
    'profile_url': 'Profile',
    'avatar_url': 'Avatar',
    'created_at': 'Created',
    'country': 'Country',
    'device': 'Device',
    'share_method': 'Share Method',
    'shared_at': 'Shared At',
    'follower_count': 'Followers',
    'following_count': 'Following',
    'video_count': 'Videos',
    'heart_count': 'Hearts',
    'private_account': 'Private',
    'dm_available': 'DMs Available',
    'bio': 'Bio',
    'signature': 'Signature',
    'previous_name': 'Previous Name',
    'profile_set_up_at': 'Profile Set Up',
    'reader_installed_at': 'Reader Installed',
    'doc_id': 'Document ID',
    'google_id': 'Google ID',
    'modified_at': 'Last Edit',
    'public_permissions': 'Public Permissions',
    'commit_sha': 'Commit',
    'repo': 'Repository',
    'emails': 'Emails',
    'noreply_emails': 'No-reply Emails',
    'is_noreply': 'Privacy-masked',
    'display_name': 'Display Name',
    'headline': 'Headline',
    'fullname': 'Full Name',
    'account_type': 'Account Type',
    'num_followers': 'Followers',
    'orgs': 'Organizations',
    'public_email': 'Public Email',
    'url_type': 'URL Type',
    'project': 'Project',
    'space_name': 'Workspace',
    'space_domain': 'Workspace Domain',
    'other_editors': 'Other Editors',
    'published_at': 'Published',
    'pin_id': 'Pin ID',
    'description': 'Description',
    'image_url': 'Image',
    'guild_id': 'Guild ID',
    'guild_created_at': 'Guild Created',
    'channel_id': 'Channel ID',
    'channel_created_at': 'Channel Created',
    'channel_internal_id': 'Channel Internal ID (Bot API: -100{id})',
    'author_username': 'Author',
    'tweet_id': 'Tweet ID',
    'message_id': 'Message ID',
    'subreddit': 'Subreddit',
    'post_url': 'Post',
    'post_title': 'Post Title',
    'message_created_at': 'Message Created',
}


def print_banner():
    line1 = f"{Colors.GRADIENT_1}   _____ __                   ______"
    line2 = f"{Colors.GRADIENT_2}  / ___// /_  ____ _________ /_  __/________ _________"
    line3 = f"{Colors.GRADIENT_3}  \\__ \\/ __ \\/ __ `/ ___/ _ \\ / / / ___/ __ `/ ___/ _ \\"
    line4 = f"{Colors.GRADIENT_4} ___/ / / / /_/ / /  /  __// / / /  / /_/ / /__/  __/"
    line5 = f"{Colors.GRADIENT_5}/____/_/ /_/\\__,_/_/   \\___//_/ /_/   \\__,_/\\___/\\___/"
    
    banner = f"""
{line1}
{line2}
{line3}
{line4}
{line5}{Colors.RESET}

      🎭 Reveal the identity behind a share link{Colors.RESET}
"""
    print(banner)


def print_result(platform: str, result: Dict[str, Any], quiet: bool = False):
    if not quiet:
        print_banner()

    platform_name = PLATFORM_NAMES.get(platform, platform.title())

    if 'error' in result:
        print(f"{Colors.RED}{Colors.BOLD}[ERROR]{Colors.RESET} {result['error']}\n")
        return

    data = result.get('data', {})

    print(f"{Colors.GREEN}{Colors.BOLD}[SUCCESS]{Colors.RESET} Identity extracted")

    for key, value in data.items():
        if value is None:
            continue

        label = FIELD_LABELS.get(key, key.replace('_', ' ').title())

        if isinstance(value, bool):
            value = 'Yes' if value else 'No'

        if isinstance(value, int) and key.endswith('_count'):
            value = f"{value:,}"

        if isinstance(value, str) and value.startswith('http'):
            value = f"{Colors.CYAN}{value}{Colors.RESET}"

        print(f"  ├─ {Colors.BOLD}{label}:{Colors.RESET} {value}")

    print()


def print_error(message: str, quiet: bool = False, details: Dict[str, Any] = None):
    if not quiet:
        print_banner()
    print(f"{Colors.RED}{Colors.BOLD}[ERROR]{Colors.RESET} {message}")
    if details:
        for key, value in details.items():
            label = FIELD_LABELS.get(key, key.replace('_', ' ').title())
            print(f"  ├─ {Colors.DIM}{label}:{Colors.RESET} {value}")
    print()


def print_supported_platforms():
    print(f"\n{Colors.BOLD}Supported platforms:{Colors.RESET}")
    for platform, name in PLATFORM_NAMES.items():
        print(f"  - {name}")
    print()


def _csv_cell(value: Any) -> str:
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def _csv_columns(records: List[Dict[str, Any]]) -> List[str]:
    base = ['url', 'platform', 'status', 'error']
    seen = set(base)
    ordered: List[str] = []
    # Stable curated order first.
    for key in FIELD_LABELS:
        ordered.append(key)
        seen.add(key)
    # Append any keys we haven't accounted for, sorted for determinism.
    extras = set()
    for rec in records:
        for key in (rec.get('data') or {}):
            if key not in seen:
                extras.add(key)
    return base + ordered + sorted(extras)


def write_csv(records: List[Dict[str, Any]], path: str) -> None:
    columns = _csv_columns(records)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for rec in records:
            data = rec.get('data') or {}
            row = []
            for col in columns:
                if col == 'url':
                    row.append(_csv_cell(rec.get('url')))
                elif col == 'platform':
                    row.append(_csv_cell(rec.get('platform')))
                elif col == 'status':
                    row.append('error' if rec.get('error') else 'success')
                elif col == 'error':
                    row.append(_csv_cell(rec.get('error')))
                else:
                    row.append(_csv_cell(data.get(col)))
            writer.writerow(row)


def write_json(records: List[Dict[str, Any]], path: str) -> None:
    payload = records[0] if len(records) == 1 else records
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write('\n')


def write_output(records: List[Dict[str, Any]], path: str) -> None:
    lower = path.lower()
    if lower.endswith('.csv'):
        write_csv(records, path)
    elif lower.endswith('.json'):
        write_json(records, path)
    else:
        raise ValueError(
            f"Unsupported output extension for {path!r}; use .csv or .json"
        )
