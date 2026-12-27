
from aqt import mw
from aqt.utils import openLink

def open_rate_this_url():
    addon_package = mw.addonManager.addonFromModule(__name__)
    rate_this_url = ""
    if (isinstance(addon_package, (int, float))
        or (isinstance(addon_package, str)
        and addon_package.isdigit())):
        rate_this_url = f"https://ankiweb.net/shared/review/{addon_package}"
    openLink(rate_this_url)