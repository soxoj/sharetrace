"""Read an X (Twitter) link without making a network request.

X serves nothing useful to an unauthenticated client, so there is no page to
parse — but a copied link carries its own provenance, and that is the part this
library is about. `s=` is the share-source code the app appends when someone
taps Copy or picks a target from the share sheet, so it describes **the person
who passed the link on**, not the author of the post.

The 71 codes are not documented by X. They were recovered from the platform's
own JavaScript and published with the Unfurl tool
(https://hindsig.ht/blog/unfurl-parsing-twitter-mastodon-linkedin/), whose
author notes he has never seen most of them in the wild and cannot promise they
are all still valid. An app update can renumber them silently. So an unknown
code is reported as unknown rather than guessed at, and the raw value always
travels with the verdict.

`t=` on the same link is deliberately not decoded. It was observed holding
steady for one device across separate shares, which makes it closer to a device
identifier than to a category, and it is not publicly reversible in any case —
the same reasoning the YouTube module applies to `si=`.
"""

from __future__ import annotations

import re
from urllib.parse import parse_qs, urlsplit

HOSTS = {'x.com', 'twitter.com', 'mobile.twitter.com'}

# Paths that look like a handle but are X's own. A handle is 1-15 of
# [A-Za-z0-9_], which these all satisfy, so the shape cannot tell them apart.
RESERVED = {
    'i', 'home', 'explore', 'search', 'notifications', 'messages', 'settings',
    'compose', 'intent', 'share', 'login', 'logout', 'signup', 'about', 'tos',
    'privacy', 'hashtag', 'account', 'help', 'download', 'jobs', 'status',
}

HANDLE_RE = re.compile(r'[A-Za-z0-9_]{1,15}')

# value -> (device, share method). Transcribed from the table linked above.
SHARE_SOURCES = {
    '01': ('Android', 'SMS'),            '02': ('Android', 'Email'),
    '03': ('Android', 'Gmail'),          '04': ('Android', 'Facebook'),
    '05': ('Android', 'WeChat'),         '06': ('Android', 'Line'),
    '07': ('Android', 'FB Messenger'),   '08': ('Android', 'WhatsApp'),
    '09': ('Android', 'Other'),          '10': ('iOS', 'Messages or SMS'),
    '11': ('iOS', 'Email'),              '12': ('iOS', 'Other'),
    '13': ('Android', 'Download'),       '14': ('iOS', 'Download'),
    '15': ('Android', 'Hangouts'),       '16': ('Android', 'Twitter DM'),
    '17': ('Twitter Web', 'Email'),      '18': ('Twitter Web', 'Download'),
    '19': ('Android', 'Copy'),           '20': ('Twitter Web', 'Copy'),
    '21': ('iOS', 'Copy'),               '22': ('iOS', 'Snapchat'),
    '23': ('Android', 'Snapchat'),       '24': ('iOS', 'WhatsApp'),
    '25': ('iOS', 'FB Messenger'),       '26': ('iOS', 'Facebook'),
    '27': ('iOS', 'Gmail'),              '28': ('iOS', 'Telegram'),
    '29': ('iOS', 'Line'),               '30': ('iOS', 'Viber'),
    '31': ('Android', 'Slack'),          '32': ('Android', 'Kakao'),
    '33': ('Android', 'Discord'),        '34': ('Android', 'Reddit'),
    '35': ('Android', 'Telegram'),       '36': ('Android', 'Instagram'),
    '37': ('Android', 'Daum'),           '38': ('iOS', 'Instagram'),
    '39': ('iOS', 'LinkedIn'),           '40': ('Android', 'LinkedIn'),
    '41': ('Gryphon', 'Copy'),           '42': ('iPhone', 'SMS'),
    '43': ('iPhone', 'Email'),           '44': ('iPhone', 'Other'),
    '45': ('iPhone', 'Download'),        '46': ('iPhone', 'Copy'),
    '47': ('iPhone', 'Snapchat'),        '48': ('iPhone', 'WhatsApp'),
    '49': ('iPhone', 'FB Messenger'),    '50': ('iPhone', 'Facebook'),
    '51': ('iPhone', 'Gmail'),           '52': ('iPhone', 'Telegram'),
    '53': ('iPhone', 'Line'),            '54': ('iPhone', 'Viber'),
    '55': ('iPhone', 'Instagram'),       '56': ('iPhone', 'LinkedIn'),
    '57': ('iPad', 'SMS'),               '58': ('iPad', 'Email'),
    '59': ('iPad', 'Other'),             '60': ('iPad', 'Download'),
    '61': ('iPad', 'Copy'),              '62': ('iPad', 'Snapchat'),
    '63': ('iPad', 'WhatsApp'),          '64': ('iPad', 'FB Messenger'),
    '65': ('iPad', 'Facebook'),          '66': ('iPad', 'Gmail'),
    '67': ('iPad', 'Telegram'),          '68': ('iPad', 'Line'),
    '69': ('iPad', 'Viber'),             '70': ('iPad', 'Instagram'),
    '71': ('iPad', 'LinkedIn'),
}


def _share_source(query: str) -> dict:
    """What the link says about whoever passed it on."""
    params = parse_qs(query)
    code = (params.get('s') or [''])[0]
    has_token = bool((params.get('t') or [''])[0])

    evidence = ', '.join(
        part for part in (f's={code}' if code else '', 't=…' if has_token else '') if part
    )
    if not evidence:
        return {}

    device, method = SHARE_SOURCES.get(code.zfill(2), (None, None)) if code.isdigit() else (None, None)
    if method:
        return {'device': device, 'share_method': f'{method} ({evidence})'}
    # An s we cannot name, or only the opaque token: report that a share sheet
    # was involved, and never invent the device.
    return {'share_method': f'x_share_button ({evidence})'}


def twitter(url: str) -> dict:
    """Identify an X post or profile URL and decode its share-source code."""
    parts = urlsplit(url)
    host = (parts.hostname or '').lower()
    if host.startswith('www.'):
        host = host[4:]
    if host not in HOSTS:
        return {'error': 'Invalid URL format for X link'}

    segments = [segment for segment in parts.path.split('/') if segment]
    if not segments:
        return {'error': 'Invalid URL format for X link'}

    handle = segments[0]
    if handle.lower() in RESERVED or not HANDLE_RE.fullmatch(handle):
        return {'error': f"'{handle}' is one of X's own paths, not a profile"}

    # `author_username`, not `username`: on every other platform in this
    # library that field is the person who shared, and here the handle in the
    # path is the one who posted. Conflating the two is exactly the misreading
    # the `s=` parameter usually gets.
    data = {
        'url_type': 'Profile',
        'author_username': handle,
        'profile': f'https://x.com/{handle}',
    }

    if len(segments) >= 3 and segments[1] in ('status', 'statuses') and segments[2].isdigit():
        data['url_type'] = 'Tweet'
        data['tweet_id'] = int(segments[2])
    elif len(segments) > 1:
        return {'error': 'Invalid URL format for X link'}

    data.update(_share_source(parts.query))
    return {'data': data}
