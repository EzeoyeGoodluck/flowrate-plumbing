"""Job photos used on the site.

Each entry: number in the original upload (for reference) -> (file name in assets/work/photos/, description).
The description is used as the alt text and as the caption.
"""

PHOTOS = {
    1: ('boiler-magnetic-filter', 'Cleaning the magnetic filter on a Baxi boiler'),
    2: ('heating-sludge', 'Sludge drained from a central heating filter'),
    4: ('basin-tap', 'Basin with a new tap and waste fitted'),
    6: ('bathroom-led-mirror', 'Round LED mirror in a new bathroom'),
    8: ('bathroom-towel-rail', 'Black towel radiator beside a new shower enclosure'),
    9: ('towel-radiator-black', 'Black flat-panel towel radiator'),
    11: ('bathroom-walk-in-shower', 'Walk-in shower with a black frame and rainfall head'),
    12: ('bathroom-vanity-toilet', 'Grey vanity units with a back-to-wall toilet'),
    13: ('bathroom-shower-cabinet', 'New bathroom with a fluted cabinet and shower enclosure'),
    15: ('bathroom-electric-shower', 'Electric shower with a black rainfall head'),
    16: ('bathroom-countertop-basin', 'Countertop basin on a grey fluted vanity unit'),
    17: ('radiator-fitting', 'Fitting a radiator under a window'),
    18: ('vertical-radiator-white', 'Tall white vertical radiator'),
    21: ('gas-hob-fitting', 'Fitting a new gas hob in a kitchen'),
    22: ('gas-hob-connecting', 'Connecting and testing a gas hob'),
    23: ('gas-hob-new', 'New black gas hob with a glass splashback'),
    24: ('shower-fitting', 'Fitting a shower in a new bathroom'),
    27: ('bathroom-basin-tap', 'Black tap and countertop basin'),
    30: ('range-cooker', 'Range cooker connected and ready to use'),
    31: ('gas-cooker', 'Freestanding gas cooker fitted'),
    32: ('gas-pipework', 'Gas and water pipework ready for a new cooker'),
    33: ('vertical-radiator-fitting', 'Fitting a vertical radiator'),
    35: ('radiator-install', 'Hanging a new vertical radiator'),
    36: ('kitchen-hob-hood', 'Gas hob and cooker hood in a finished kitchen'),
    37: ('heat-exchanger-before', 'Boiler heat exchanger before cleaning'),
    39: ('heat-exchanger-after', 'Boiler heat exchanger after cleaning'),
    40: ('boiler-servicing', 'Servicing a gas boiler'),
    42: ('power-flush', 'Power flushing a central heating system'),
    50: ('shower-before', 'Old shower enclosure before replacement'),
    51: ('shower-enclosure-fitting', 'Fitting a new shower enclosure'),
    53: ('shower-after', 'New black-framed shower enclosure'),
    54: ('towel-rail-fitting', 'Fitting a chrome towel rail'),
    55: ('towel-rail-chrome', 'Chrome towel rail fitted'),
    60: ('sink-plumbing', 'Plumbing in a new kitchen sink'),
    61: ('sink-waste-pipework', 'New waste pipework under a double sink'),
    62: ('utility-before', 'Utility room before the work started'),
    63: ('utility-sink', 'New utility room sink and worktop'),
    64: ('utility-after', 'Finished utility room with the washing machine and dryer plumbed in'),
    68: ('outside-tap-fitting', 'Fitting an outside tap'),
    69: ('outside-tap', 'New brass outside tap'),
    71: ('under-sink-pipework', 'Copper and waste pipework under a sink'),
    73: ('electric-shower', 'Electric shower fitted'),
    79: ('boiler-pipework', 'Baxi boiler with neat copper pipework'),
    83: ('cloakroom', 'Cloakroom with a vanity basin and toilet'),
    85: ('boiler-repair', 'Working inside a boiler'),
    86: ('bathroom-finished', 'Finished bathroom with a bath screen and vanity unit'),
    87: ('boiler-new-baxi', 'New Baxi boiler installed'),
    91: ('gas-hob-lit', 'Gas hob with every burner lit after testing'),
    92: ('kitchen-hob-oven', 'Gas hob and built-in oven in a finished kitchen'),
    93: ('boiler-install-work', 'Boiler installation in progress'),
    96: ('pipework-measuring', 'Measuring new copper pipework'),
    97: ('engineer-testing', 'Testing with a gas analyser'),
    98: ('boiler-install-finishing', 'Finishing a new Baxi boiler installation'),
    99: ('gas-hob-stainless', 'Stainless steel gas hob fitted'),
}

HOME_HERO = 21

# Before/after pairs: (before, after, title, text)
PAIRS = [
    (50, 53, 'Shower enclosure', 'An old shower door replaced with a new black-framed enclosure.'),
    (62, 64, 'Utility room', 'An empty conservatory turned into a utility room with a new sink, washing machine and dryer.'),
    (37, 39, 'Boiler heat exchanger', 'Built-up deposits cleaned off during a boiler service.'),
]

MEET_ENGINEER = [35, 97, 98, 51]
HOME_GALLERY = [11, 23, 87, 18, 63, 86]

SERVICE_PHOTOS = {
    'boiler-installation': [98, 87, 79, 1],
    'boiler-servicing': [40, 85],
    'boiler-repairs': [97, 93, 96],
    'central-heating': [35, 18, 9, 42],
    'gas-cookers-hobs-fires': [22, 91, 30, 32],
    'bathroom-renovations': [11, 12, 16, 86],
    'general-plumbing': [68, 69, 63, 4],
    'leak-repairs': [60, 71, 61],
}
# Extra before/after sliders on service pages: slug -> list of (before, after, text)
SERVICE_PAIRS = {
    'boiler-servicing': [(37, 39, 'A boiler heat exchanger before and after cleaning during a service.')],
    'bathroom-renovations': [(50, 53, 'An old shower door replaced with a new black-framed enclosure.')],
}

ABOUT_PHOTOS = [35, 22, 98, 97]

# The Our work page, grouped like a trade profile's albums.
GALLERY = [
    ('Bathrooms', [11, 13, 12, 16, 6, 8, 15, 27, 86, 83, 53, 55, 24, 51, 73]),
    ('Kitchens &amp; gas hobs', [21, 22, 23, 91, 30, 31, 92, 99, 36, 32]),
    ('Boilers', [98, 87, 79, 1, 40, 85, 93, 97]),
    ('Radiators &amp; heating', [35, 18, 33, 9, 54, 17, 42, 2]),
    ('Plumbing', [68, 69, 63, 64, 60, 61, 4, 71]),
]
