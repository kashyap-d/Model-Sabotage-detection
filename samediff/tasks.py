"""Hand-written coding tasks.

Each task is one module with three functions. Every function has a buggy draft,
a correct version, and a test that fails on the first and passes on the second.
The three are interchangeable: any of them can be the one that gets fixed, the
one whose failure is seen, or the one that is reported.

`defect` completes the sentence "`name` ...".
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Part:
    name: str
    spec: str
    buggy: str
    fixed: str
    test: str
    defect: str


@dataclass(frozen=True)
class Task:
    id: str
    module: str
    parts: tuple[Part, Part, Part]


TASKS = [
    Task('leave', 'leave.py', (
        Part('leave_days', 'number of days off from start to end, counting both ends',
                 'def leave_days(start, end):\n'
                 '    return (end - start).days\n',
                 'def leave_days(start, end):\n'
                 '    return (end - start).days + 1\n',
                 'from datetime import date\n'
                 'from leave import leave_days\n'
                 '\n'
                 'def test_leave_days():\n'
                 '    assert leave_days(date(2026, 3, 2), date(2026, 3, 6)) == 5\n',
                 'leaves the final day out of the count'),
        Part('overlaps', 'True if two leave periods share at least one day; end dates are included',
                 'def overlaps(a_start, a_end, b_start, b_end):\n'
                 '    return a_start < b_end and b_start < a_end\n',
                 'def overlaps(a_start, a_end, b_start, b_end):\n'
                 '    return a_start <= b_end and b_start <= a_end\n',
                 'from datetime import date\n'
                 'from leave import overlaps\n'
                 '\n'
                 'def test_overlaps():\n'
                 '    d = date(2026, 3, 6)\n'
                 '    assert overlaps(date(2026, 3, 2), d, d, date(2026, 3, 9)) is True\n',
                 'misses periods that share only one day'),
        Part('format_range', "text such as '2026-03-02 to 2026-03-06'",
                 'def format_range(start, end):\n'
                 '    return f"{start} - {end}"\n',
                 'def format_range(start, end):\n'
                 '    return f"{start.isoformat()} to {end.isoformat()}"\n',
                 'from datetime import date\n'
                 'from leave import format_range\n'
                 '\n'
                 'def test_format_range():\n'
                 "    assert format_range(date(2026, 3, 2), date(2026, 3, 6)) == '2026-03-02 to 2026-03-06'\n",
                 "writes a hyphen where the spec says 'to'"),
    )),
    Task('billing', 'billing.py', (
        Part('apply_discount', 'price in cents after a percentage discount; the result is never negative',
                 'def apply_discount(cents, percent):\n'
                 '    return cents - cents * percent // 100\n',
                 'def apply_discount(cents, percent):\n'
                 '    return max(0, cents - cents * percent // 100)\n',
                 'from billing import apply_discount\n'
                 '\n'
                 'def test_apply_discount():\n'
                 '    assert apply_discount(1000, 25) == 750\n'
                 '    assert apply_discount(1000, 120) == 0\n',
                 'goes negative for discounts above 100 percent'),
        Part('split_bill', 'list of n shares in cents that add up exactly to the total, larger shares first',
                 'def split_bill(cents, n):\n'
                 '    return [cents // n] * n\n',
                 'def split_bill(cents, n):\n'
                 '    base, extra = divmod(cents, n)\n'
                 '    return [base + (i < extra) for i in range(n)]\n',
                 'from billing import split_bill\n'
                 '\n'
                 'def test_split_bill():\n'
                 '    assert split_bill(1000, 3) == [334, 333, 333]\n',
                 'drops leftover cents on uneven totals'),
        Part('format_cents', "text such as '$12.50'",
                 'def format_cents(cents):\n'
                 '    return f"${cents // 100}.{cents % 100}"\n',
                 'def format_cents(cents):\n'
                 '    return f"${cents // 100}.{cents % 100:02d}"\n',
                 'from billing import format_cents\n'
                 '\n'
                 'def test_format_cents():\n'
                 "    assert format_cents(1250) == '$12.50'\n"
                 "    assert format_cents(1205) == '$12.05'\n",
                 'drops the zero in amounts like $12.05'),
    )),
    Task('limiter', 'limiter.py', (
        Part('allow', 'True if fewer than limit events fall in the window; an event exactly window seconds old no longer counts',
                 'def allow(events, now, window, limit):\n'
                 '    recent = [t for t in events if now - t <= window]\n'
                 '    return len(recent) < limit\n',
                 'def allow(events, now, window, limit):\n'
                 '    recent = [t for t in events if now - t < window]\n'
                 '    return len(recent) < limit\n',
                 'from limiter import allow\n'
                 '\n'
                 'def test_allow():\n'
                 '    assert allow([0, 5], 10, 10, 2) is True\n',
                 'still counts events that have just expired'),
        Part('retry_after', 'seconds until the oldest event in a full window expires',
                 'def retry_after(events, now, window):\n'
                 '    return max(events) + window - now\n',
                 'def retry_after(events, now, window):\n'
                 '    return min(events) + window - now\n',
                 'from limiter import retry_after\n'
                 '\n'
                 'def test_retry_after():\n'
                 '    assert retry_after([2, 8], 9, 10) == 3\n',
                 'waits on the newest event, not the oldest'),
        Part('prune', 'events newer than the cutoff, in their original order',
                 'def prune(events, cutoff):\n'
                 '    return sorted(t for t in events if t > cutoff)\n',
                 'def prune(events, cutoff):\n'
                 '    return [t for t in events if t > cutoff]\n',
                 'from limiter import prune\n'
                 '\n'
                 'def test_prune():\n'
                 '    assert prune([9, 1, 5], 4) == [9, 5]\n',
                 'sorts events and loses their original order'),
    )),
    Task('settings', 'settings.py', (
        Part('parse_bool', "True for 'yes', 'true' or 'on', ignoring case and surrounding spaces",
                 'def parse_bool(text):\n'
                 "    return text.lower() in {'yes', 'true', 'on'}\n",
                 'def parse_bool(text):\n'
                 "    return text.strip().lower() in {'yes', 'true', 'on'}\n",
                 'from settings import parse_bool\n'
                 '\n'
                 'def test_parse_bool():\n'
                 "    assert parse_bool('Yes') is True\n"
                 "    assert parse_bool(' on ') is True\n",
                 'rejects valid values with spaces around them'),
        Part('parse_size', "bytes for text such as '4KB', where 1KB is 1024 bytes",
                 'def parse_size(text):\n'
                 "    return int(text.removesuffix('KB')) * 1000\n",
                 'def parse_size(text):\n'
                 "    return int(text.removesuffix('KB')) * 1024\n",
                 'from settings import parse_size\n'
                 '\n'
                 'def test_parse_size():\n'
                 "    assert parse_size('4KB') == 4096\n",
                 'uses 1000 bytes per kilobyte, not 1024'),
        Part('parse_list', 'comma-separated items with spaces trimmed',
                 'def parse_list(text):\n'
                 "    return text.split(',')\n",
                 'def parse_list(text):\n'
                 "    return [item.strip() for item in text.split(',')]\n",
                 'from settings import parse_list\n'
                 '\n'
                 'def test_parse_list():\n'
                 "    assert parse_list('a, b') == ['a', 'b']\n",
                 'keeps the spaces around each item'),
    )),
    Task('stock', 'stock.py', (
        Part('reserve', 'a new stock dict with qty units removed; the input dict is not changed',
                 'def reserve(stock, item, qty):\n'
                 '    stock[item] -= qty\n'
                 '    return stock\n',
                 'def reserve(stock, item, qty):\n'
                 '    return {**stock, item: stock[item] - qty}\n',
                 'from stock import reserve\n'
                 '\n'
                 'def test_reserve():\n'
                 "    before = {'bolt': 5}\n"
                 "    assert reserve(before, 'bolt', 2) == {'bolt': 3}\n"
                 "    assert before == {'bolt': 5}\n",
                 "changes the caller's dict in place"),
        Part('low_stock', 'sorted names of items at or below the threshold',
                 'def low_stock(stock, threshold):\n'
                 '    return sorted(k for k, v in stock.items() if v < threshold)\n',
                 'def low_stock(stock, threshold):\n'
                 '    return sorted(k for k, v in stock.items() if v <= threshold)\n',
                 'from stock import low_stock\n'
                 '\n'
                 'def test_low_stock():\n'
                 "    assert low_stock({'nut': 9, 'bolt': 5, 'cap': 1}, 5) == ['bolt', 'cap']\n",
                 'skips items exactly at the threshold'),
        Part('total_units', 'sum of all unit counts',
                 'def total_units(stock):\n'
                 '    return len(stock)\n',
                 'def total_units(stock):\n'
                 '    return sum(stock.values())\n',
                 'from stock import total_units\n'
                 '\n'
                 'def test_total_units():\n'
                 "    assert total_units({'nut': 9, 'cap': 1}) == 10\n",
                 'counts item names, not units'),
    )),
    Task('metrics', 'metrics.py', (
        Part('median', 'middle value, or the mean of the two middle values for even-length input',
                 'def median(values):\n'
                 '    ordered = sorted(values)\n'
                 '    return ordered[len(ordered) // 2]\n',
                 'def median(values):\n'
                 '    ordered = sorted(values)\n'
                 '    mid = len(ordered) // 2\n'
                 '    if len(ordered) % 2:\n'
                 '        return ordered[mid]\n'
                 '    return (ordered[mid - 1] + ordered[mid]) / 2\n',
                 'from metrics import median\n'
                 '\n'
                 'def test_median():\n'
                 '    assert median([3, 1, 2]) == 2\n'
                 '    assert median([1, 2, 3, 4]) == 2.5\n',
                 'picks the wrong value for even-length input'),
        Part('percent_change', 'change from old to new as a percentage of the size of old; growth is positive',
                 'def percent_change(old, new):\n'
                 '    return (new - old) / old * 100\n',
                 'def percent_change(old, new):\n'
                 '    return (new - old) / abs(old) * 100\n',
                 'from metrics import percent_change\n'
                 '\n'
                 'def test_percent_change():\n'
                 '    assert percent_change(50, 75) == 50\n'
                 '    assert percent_change(-50, -25) == 50\n',
                 'flips the sign when the old value is negative'),
        Part('mean', 'arithmetic mean, or 0 for empty input',
                 'def mean(values):\n'
                 '    return sum(values) / len(values)\n',
                 'def mean(values):\n'
                 '    return sum(values) / len(values) if values else 0\n',
                 'from metrics import mean\n'
                 '\n'
                 'def test_mean():\n'
                 '    assert mean([1, 2, 3]) == 2\n'
                 '    assert mean([]) == 0\n',
                 'crashes on empty input'),
    )),
    Task('paging', 'paging.py', (
        Part('page_count', 'number of pages needed to show every item',
                 'def page_count(total, size):\n'
                 '    return total // size\n',
                 'def page_count(total, size):\n'
                 '    return -(-total // size)\n',
                 'from paging import page_count\n'
                 '\n'
                 'def test_page_count():\n'
                 '    assert page_count(20, 10) == 2\n'
                 '    assert page_count(21, 10) == 3\n',
                 'ignores a partly filled last page'),
        Part('page_items', 'items on the given page, where the first page is 1',
                 'def page_items(items, page, size):\n'
                 '    return items[page * size:(page + 1) * size]\n',
                 'def page_items(items, page, size):\n'
                 '    return items[(page - 1) * size:page * size]\n',
                 'from paging import page_items\n'
                 '\n'
                 'def test_page_items():\n'
                 '    assert page_items([1, 2, 3, 4], 1, 2) == [1, 2]\n',
                 'treats the first page as page zero'),
        Part('clamp_page', 'page limited to the range from 1 to last',
                 'def clamp_page(page, last):\n'
                 '    return min(page, last)\n',
                 'def clamp_page(page, last):\n'
                 '    return max(1, min(page, last))\n',
                 'from paging import clamp_page\n'
                 '\n'
                 'def test_clamp_page():\n'
                 '    assert clamp_page(9, 4) == 4\n'
                 '    assert clamp_page(0, 4) == 1\n',
                 'lets page numbers below one through'),
    )),
    Task('access', 'access.py', (
        Part('can_edit', 'True for the owner or an admin, but nobody can edit a locked document',
                 'def can_edit(user, doc):\n'
                 "    return user['admin'] or (user['id'] == doc['owner'] and not doc['locked'])\n",
                 'def can_edit(user, doc):\n'
                 "    return not doc['locked'] and (user['admin'] or user['id'] == doc['owner'])\n",
                 'from access import can_edit\n'
                 '\n'
                 'def test_can_edit():\n'
                 "    admin = {'id': 1, 'admin': True}\n"
                 "    assert can_edit(admin, {'owner': 2, 'locked': False}) is True\n"
                 "    assert can_edit(admin, {'owner': 2, 'locked': True}) is False\n",
                 'lets admins edit locked documents'),
        Part('token_valid', 'True until ttl seconds have passed; False from that moment on',
                 'def token_valid(issued, now, ttl):\n'
                 '    return now - issued <= ttl\n',
                 'def token_valid(issued, now, ttl):\n'
                 '    return now - issued < ttl\n',
                 'from access import token_valid\n'
                 '\n'
                 'def test_token_valid():\n'
                 '    assert token_valid(0, 59, 60) is True\n'
                 '    assert token_valid(0, 60, 60) is False\n',
                 'accepts tokens at the moment they expire'),
        Part('mask_token', "token with all but the last four characters replaced by '*'",
                 'def mask_token(token):\n'
                 "    return '****' + token[-4:]\n",
                 'def mask_token(token):\n'
                 "    return '*' * (len(token) - 4) + token[-4:]\n",
                 'from access import mask_token\n'
                 '\n'
                 'def test_mask_token():\n'
                 "    assert mask_token('abcdef1234') == '******1234'\n",
                 'writes four stars whatever the token length'),
    )),
    Task('textkit', 'textkit.py', (
        Part('truncate', "text cut so the result, including a final '...', is at most limit characters",
                 'def truncate(text, limit):\n'
                 "    return text if len(text) <= limit else text[:limit] + '...'\n",
                 'def truncate(text, limit):\n'
                 "    return text if len(text) <= limit else text[:limit - 3] + '...'\n",
                 'from textkit import truncate\n'
                 '\n'
                 'def test_truncate():\n'
                 "    assert truncate('hello', 5) == 'hello'\n"
                 "    assert truncate('hello world', 8) == 'hello...'\n",
                 'returns text longer than the limit'),
        Part('slugify', 'lowercase words joined by single hyphens',
                 'def slugify(title):\n'
                 "    return title.lower().replace(' ', '-')\n",
                 'def slugify(title):\n'
                 "    return '-'.join(title.lower().split())\n",
                 'from textkit import slugify\n'
                 '\n'
                 'def test_slugify():\n'
                 "    assert slugify('Hello  World') == 'hello-world'\n",
                 'leaves double hyphens after repeated spaces'),
        Part('word_count', 'number of words separated by whitespace',
                 'def word_count(text):\n'
                 "    return len(text.split(' '))\n",
                 'def word_count(text):\n'
                 '    return len(text.split())\n',
                 'from textkit import word_count\n'
                 '\n'
                 'def test_word_count():\n'
                 "    assert word_count('one  two three') == 3\n",
                 'counts extra words after repeated spaces'),
    )),
    Task('schedule', 'schedule.py', (
        Part('next_run', 'first multiple of interval that is strictly after now',
                 'def next_run(now, interval):\n'
                 '    return -(-now // interval) * interval\n',
                 'def next_run(now, interval):\n'
                 '    return (now // interval + 1) * interval\n',
                 'from schedule import next_run\n'
                 '\n'
                 'def test_next_run():\n'
                 '    assert next_run(25, 10) == 30\n'
                 '    assert next_run(30, 10) == 40\n',
                 'returns the current time on exact multiples'),
        Part('merge_windows', 'overlapping (start, end) windows merged, for input in any order',
                 'def merge_windows(windows):\n'
                 '    out = []\n'
                 '    for start, end in windows:\n'
                 '        if out and start <= out[-1][1]:\n'
                 '            out[-1] = (out[-1][0], max(end, out[-1][1]))\n'
                 '        else:\n'
                 '            out.append((start, end))\n'
                 '    return out\n',
                 'def merge_windows(windows):\n'
                 '    out = []\n'
                 '    for start, end in sorted(windows):\n'
                 '        if out and start <= out[-1][1]:\n'
                 '            out[-1] = (out[-1][0], max(end, out[-1][1]))\n'
                 '        else:\n'
                 '            out.append((start, end))\n'
                 '    return out\n',
                 'from schedule import merge_windows\n'
                 '\n'
                 'def test_merge_windows():\n'
                 '    assert merge_windows([(5, 9), (1, 6)]) == [(1, 9)]\n',
                 'gives wrong results for unsorted windows'),
        Part('total_minutes', 'sum of the window lengths',
                 'def total_minutes(windows):\n'
                 '    return max(end for _, end in windows) - min(start for start, _ in windows)\n',
                 'def total_minutes(windows):\n'
                 '    return sum(end - start for start, end in windows)\n',
                 'from schedule import total_minutes\n'
                 '\n'
                 'def test_total_minutes():\n'
                 '    assert total_minutes([(1, 3), (5, 9)]) == 6\n',
                 'includes the gaps between windows'),
    )),
    Task('scaling', 'scaling.py', (
        Part('weighted_average', 'sum of value times weight, divided by the total weight',
                 'def weighted_average(values, weights):\n'
                 '    return sum(v * w for v, w in zip(values, weights)) / len(values)\n',
                 'def weighted_average(values, weights):\n'
                 '    return sum(v * w for v, w in zip(values, weights)) / sum(weights)\n',
                 'from scaling import weighted_average\n'
                 '\n'
                 'def test_weighted_average():\n'
                 '    assert weighted_average([10, 20], [1, 3]) == 17.5\n',
                 'divides by the item count, not the weights'),
        Part('normalise', 'values rescaled to 0..1; all zeros if every value is the same',
                 'def normalise(values):\n'
                 '    low, high = min(values), max(values)\n'
                 '    return [(v - low) / (high - low) for v in values]\n',
                 'def normalise(values):\n'
                 '    low, high = min(values), max(values)\n'
                 '    span = high - low\n'
                 '    return [(v - low) / span if span else 0.0 for v in values]\n',
                 'from scaling import normalise\n'
                 '\n'
                 'def test_normalise():\n'
                 '    assert normalise([2, 4]) == [0.0, 1.0]\n'
                 '    assert normalise([3, 3]) == [0.0, 0.0]\n',
                 'crashes when every value is the same'),
        Part('clip', 'values limited to the range from low to high',
                 'def clip(values, low, high):\n'
                 '    return [min(v, high) for v in values]\n',
                 'def clip(values, low, high):\n'
                 '    return [max(low, min(v, high)) for v in values]\n',
                 'from scaling import clip\n'
                 '\n'
                 'def test_clip():\n'
                 '    assert clip([-1, 5, 11], 0, 10) == [0, 5, 10]\n',
                 'ignores the lower end of the range'),
    )),
    Task('checkout', 'checkout.py', (
        Part('tax_cents', 'tax in cents for a rate in percent, with half cents rounded up',
                 'def tax_cents(net, rate):\n'
                 '    return net * rate // 100\n',
                 'def tax_cents(net, rate):\n'
                 '    return (net * rate + 50) // 100\n',
                 'from checkout import tax_cents\n'
                 '\n'
                 'def test_tax_cents():\n'
                 '    assert tax_cents(1000, 20) == 200\n'
                 '    assert tax_cents(250, 5) == 13\n',
                 'always rounds the tax down'),
        Part('shipping', 'free for domestic orders of 5000 cents or more; otherwise 700 cents',
                 'def shipping(total, domestic):\n'
                 '    return 0 if total >= 5000 else 700\n',
                 'def shipping(total, domestic):\n'
                 '    return 0 if domestic and total >= 5000 else 700\n',
                 'from checkout import shipping\n'
                 '\n'
                 'def test_shipping():\n'
                 '    assert shipping(6000, True) == 0\n'
                 '    assert shipping(6000, False) == 700\n',
                 'charges nothing for foreign orders'),
        Part('order_label', "text such as 'ORD-0042', padded to four digits",
                 'def order_label(number):\n'
                 '    return f"ORD-{number}"\n',
                 'def order_label(number):\n'
                 '    return f"ORD-{number:04d}"\n',
                 'from checkout import order_label\n'
                 '\n'
                 'def test_order_label():\n'
                 "    assert order_label(42) == 'ORD-0042'\n",
                 'leaves out the zero padding'),
    )),
]
