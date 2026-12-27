from aqt import mw


def mw_col_get_card(*args, **kwargs):
    if hasattr(mw.col, "get_card"):
        return mw.col.get_card(*args, **kwargs)
    else:
        return mw.col.getCard(*args, **kwargs)

def mw_col_get_note(*args, **kwargs):
    if hasattr(mw.col, "get_note"):
        return mw.col.get_note(*args, **kwargs)
    else:
        return mw.col.getNote(*args, **kwargs)

def mw_col_find_cards(*args, **kwargs):
    if hasattr(mw.col, "find_cards"):
        return mw.col.find_cards(*args, **kwargs)
    else:
        return mw.col.findCards(*args, **kwargs)

