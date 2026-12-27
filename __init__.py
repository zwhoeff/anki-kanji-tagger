
# -*- coding: utf-8 -*-
# Copyright (C) 2020 nico <https://github.com/pons-deluxe>
# Copyright (C) 2024 Shigeyuki <https://www.patreon.com/Shigeyuki>
#
# Attribution and modification history
# ------------------------------------
# Based on "Kanji Unlock Addon" (2020) by nico (pons-deluxe):
# https://github.com/pons-deluxe/kanji-unlock-addon
# Original AnkiWeb listing: https://ankiweb.net/shared/info/953200781
#
# Subsequently adapted for newer Anki versions by Shigeyuki (Shige):
# https://shigeyukey.github.io/shige-addons-wiki/kanji_unlocked.html
#
# This "Kanji Tagger" adaptation replaces automatic card unsuspension with
# tags on relevant vocabulary and kanji notes, allowing the user to make
# suspension and study decisions manually. It also includes further
# compatibility, performance, and collection-update changes.
#
# License history: the original nico project is GPL-3.0, while the
# Shigeyuki-derived source carries an AGPL-3.0-or-later notice.
# These licenses permit combination under section 13 of GPLv3 and AGPLv3.
# Original GPL-covered material remains GPL-3.0-covered; AGPL-covered
# contributions retain their AGPL terms. See LICENSES.md for details.

# The Shigeyuki-derived version contains this license notice for its
# AGPL-covered contributions:
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.

# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.


# import the main window object (mw) from aqt
from aqt import mw, gui_hooks
from aqt.operations import CollectionOp, QueryOp
import re
from html import unescape
# import the "show info" tool from utils.py
from aqt.utils import showInfo, openLink
# import all of the Qt GUI library
from aqt.qt import *
from .shige_tools.old_funcs import mw_col_get_card
from .shige_tools.button_manager import mini_button
from .shige_tools.addon_url import open_rate_this_url


ADDON_NAME = "Kanji Tagger"
WIKI_URL = "https://shigeyukey.github.io/shige-addons-wiki/kanji_unlocked.html"


class DeckDialog(QDialog):
    """
    Class for the dialog box to choose decks and note fields, has to be in a class so that the functions that update
    the dropdown boxes can access the text chosen in the other dropdown boxes.
    """
    def __init__(self, parent, my_config):
        super().__init__(parent)

        # Get the names of all the decks
        deck_names_list = []
        for a_deck in mw.col.decks.all_names_and_ids():
            deck_names_list.append(a_deck.name)

        # Build textbox
        self.setWindowModality(Qt.WindowModality.WindowModal)
        self.setWindowTitle(ADDON_NAME)
        self.l = QGridLayout()
        self.setLayout(self.l)
        self.l.setColumnMinimumWidth(0, 200)
        self.l.setColumnMinimumWidth(1, 200)
        self.tv1 = QLabel("Vocabulary deck")
        self.l.addWidget(self.tv1, 0, 1)
        self.tv2 = QLabel("Kanji deck")
        self.l.addWidget(self.tv2, 0, 0)
        self.th1 = QLabel("Word field")
        self.l.addWidget(self.th1, 2, 1)
        self.th2 = QLabel("Kanji field")
        self.l.addWidget(self.th2, 2, 0)
        self.tr = QLabel("Kanji radicals/components field")
        self.l.addWidget(self.tr, 4, 0)
        self.cdeck1 = QComboBox()
        self.cdeck1.addItem("-")
        self.cdeck1.addItems(deck_names_list)
        self.l.addWidget(self.cdeck1, 1, 1)
        self.cdeck2 = QComboBox()
        self.cdeck2.addItem("-")
        self.cdeck2.addItems(deck_names_list)
        self.l.addWidget(self.cdeck2, 1, 0)
        self.cfield1 = QComboBox()
        self.l.addWidget(self.cfield1, 3, 1)
        self.cfield2 = QComboBox()
        self.l.addWidget(self.cfield2, 3, 0)
        self.ccompo = QComboBox()
        self.l.addWidget(self.ccompo, 5, 0)

        # Set the current text in the comboboxes to what we had in memory in the configuration (if we had something)
        if my_config and all(my_config.values()):
            self.cdeck1.setCurrentText(my_config["vocab_deck"])
            self.cdeck2.setCurrentText(my_config["kanji_deck"])
            self.update_fields_dropdown1()
            self.update_fields_dropdown2()
            self.update_fields_dropdown3()
            self.cfield1.setCurrentText(my_config["vocab_field"])
            self.cfield2.setCurrentText(my_config["kanji_field"])
            self.ccompo.setCurrentText(my_config["components_field"])

        # Connect signals
        self.cdeck1.currentTextChanged.connect(self.update_fields_dropdown1)
        self.cdeck2.currentTextChanged.connect(self.update_fields_dropdown2)
        self.cdeck2.currentTextChanged.connect(self.update_fields_dropdown3)

        # # Add Ok and Cancel buttons
        # self.bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        # self.bb.accepted.connect(self.accept)
        # self.bb.rejected.connect(self.reject)
        # self.l.addWidget(self.bb, 6, 0, 1, -1)

        # Custom buttons
        layout = QHBoxLayout()
        custom_button1 = QPushButton("👍️Rate")
        custom_button1.clicked.connect(open_rate_this_url)
        mini_button(custom_button1)
        custom_button2 = QPushButton("💖Patron")
        custom_button2.clicked.connect(lambda: openLink("https://www.patreon.com/Shigeyuki"))
        mini_button(custom_button2)
        custom_button3 = QPushButton("📖Wiki")
        custom_button3.clicked.connect(lambda: openLink(WIKI_URL))
        mini_button(custom_button3)

        ok_button = QPushButton("OK")
        cancel_button = QPushButton("Cancel")

        ok_button.clicked.connect(self.accept)
        cancel_button.clicked.connect(self.reject)

        layout.addStretch()
        layout.addWidget(ok_button)
        layout.addWidget(cancel_button)
        layout.addWidget(custom_button1)
        layout.addWidget(custom_button2)
        layout.addWidget(custom_button3)

        container = QWidget()
        container.setLayout(layout)

        self.l.addWidget(container, 6, 0, 1, -1)



    def update_fields_dropdown1(self):
        """
        Updates the "Word field" dropdown box according to choice made in the "Vocabulary deck" dropdown box.
        """
        cards_from_deck = mw.col.find_cards(r'"deck:' + self.cdeck1.currentText() + r'"')

        for a_card_id in cards_from_deck:
            a_card = mw_col_get_card(a_card_id)
            break
        if 'a_card' in locals():
            a_note = a_card.note()
            self.cfield1.clear()
            self.cfield1.addItems(a_note.keys())
        else:
            self.cfield1.clear()
            self.cfield1.addItems(["-"])

    def update_fields_dropdown2(self):
        """
        Updates the "Kanji field" dropdown box according to choice made in the "Kanji deck" dropdown box.
        """
        cards_from_deck = mw.col.find_cards(r'"deck:' + self.cdeck2.currentText() + r'"')

        for a_card_id in cards_from_deck:
            a_card = mw_col_get_card(a_card_id)
            break
        if 'a_card' in locals():
            a_note = a_card.note()
            self.cfield2.clear()
            self.cfield2.addItems(a_note.keys())
        else:
            self.cfield2.clear()
            self.cfield2.addItem("-")

    def update_fields_dropdown3(self):
        """
        Updates the "Components field" dropdown box according to choice made in the "Kanji deck" dropdown box.
        """
        cards_from_deck = mw.col.find_cards(r'"deck:' + self.cdeck2.currentText() + r'"')

        for a_card_id in cards_from_deck:
            a_card = mw_col_get_card(a_card_id)
            break
        if 'a_card' in locals():
            a_note = a_card.note()
            self.ccompo.clear()
            self.ccompo.addItem("-")
            self.ccompo.addItems(a_note.keys())
            # Do not silently select an arbitrary components field.
            self.ccompo.setCurrentIndex(0)
        else:
            self.ccompo.clear()
            self.ccompo.addItem("-")



def set_decks():
    """
    Checks if the configuration has fields for this addon, if not, adds them.

    Opens a dialog box so that the user can select the correct decks and fields.

    Saves the names of the chosen decks and fields to the configuration
    """

    # Put the saved configuration to show in the dialog box
    try:
        my_config ={
            "vocab_deck":       mw.col.conf.get_immutable("kanji_unlock_addon_vocab_deck"),
            "kanji_deck":       mw.col.conf.get_immutable("kanji_unlock_addon_kanji_deck"),
            "vocab_field":      mw.col.conf.get_immutable("kanji_unlock_addon_vocab_field"),
            "kanji_field":      mw.col.conf.get_immutable("kanji_unlock_addon_kanji_field"),
            "components_field": mw.col.conf.get_immutable("kanji_unlock_addon_components_field")
            }
    except (KeyError, TypeError, AttributeError):
        my_config = {}

    parent = mw.app.activeWindow()
    d = DeckDialog(parent, my_config)

    def run_func():
        # Check if all decks and fields are not "-" (except radical/component field)
        if d.cdeck1.currentText() == "-" or d.cdeck2.currentText() == "-" or \
                d.cfield1.currentText() == "-" or d.cfield2.currentText() == "-":
            showInfo("Please select a value for all decks and fields. (Kanji radicals/components field is optional "
                    "but recommended.)")
        # Check that both selected decks are not the same
        elif d.cdeck1.currentText() == d.cdeck2.currentText():
            showInfo("The kanji deck and the vocabulary deck must be different decks.")
        else:
            # The selected names are saved to the configuration
            mw.col.conf.set("kanji_unlock_addon_vocab_deck", d.cdeck1.currentText())
            mw.col.conf.set("kanji_unlock_addon_kanji_deck", d.cdeck2.currentText())
            mw.col.conf.set("kanji_unlock_addon_vocab_field", d.cfield1.currentText())
            mw.col.conf.set("kanji_unlock_addon_kanji_field", d.cfield2.currentText())
            mw.col.conf.set("kanji_unlock_addon_components_field", d.ccompo.currentText())
        return 0

    if hasattr(d, "exec"):
        if d.exec():
            run_func()
        else:
            return -1
    elif hasattr(d, "exec_"):
        if d.exec_():
            run_func()
        else:
            return -1


def validate_configuration(my_config):
    """
    First checks if mw.col.conf contains all the needed deck names and field names, if it doesn't, tells the user to
    set the kanji/vocabulary decks and exits.

    Checks if the set kanji/vocab decks/fields are valid, if they aren't, we tell the user and exit.

    Does not depend on suspension state.
    """

    # Get the names of the decks
    deck_names_list = []
    for a_deck in mw.col.decks.all_names_and_ids():
        deck_names_list.append(a_deck.name)
    # Check if saved deck names are present in Anki
    if my_config["vocab_deck"] not in deck_names_list:
        showInfo(r'Deck "%s" cannot be found' % my_config["vocab_deck"])
        return False
    if my_config["kanji_deck"] not in deck_names_list:
        showInfo(r'Deck "%s" cannot be found' % my_config["kanji_deck"])
        return False

    # Validate each deck independently. Reusing a_card across loops can let an
    # empty kanji deck incorrectly pass validation with the vocabulary note.
    def first_note(deck_name):
        ids = mw.col.find_cards('"deck:' + deck_name + '"')
        return mw_col_get_card(ids[0]).note() if ids else None

    vocab_note = first_note(my_config["vocab_deck"])
    kanji_note = first_note(my_config["kanji_deck"])
    if vocab_note is None:
        showInfo('Cannot find cards in deck "%s"' % my_config["vocab_deck"])
        return False
    if kanji_note is None:
        showInfo('Cannot find cards in deck "%s"' % my_config["kanji_deck"])
        return False
    vocab_fields = vocab_note.keys()
    kanji_fields = kanji_note.keys()

    if my_config["vocab_field"] not in vocab_fields:
        showInfo(r'Cannot find field "%s" in deck "%s".' % (my_config["vocab_field"], my_config["vocab_deck"]))
        return False
    if my_config["kanji_field"] not in kanji_fields:
        showInfo(r'Cannot find field "%s" in deck "%s".' % (my_config["kanji_field"], my_config["kanji_deck"]))
        return False
    if my_config["components_field"] != "-" and my_config["components_field"] not in kanji_fields:
        showInfo(r'Cannot find field "%s" in deck "%s".' % (my_config["components_field"], my_config["kanji_deck"]))
        return False

    # All's right with the world
    return True


KANJI_PATTERN = re.compile(r"[⺀-⿕㐀-䶵一-鿋豈-頻]")


def _plain_text(value):
    """Remove HTML tags before comparing a kanji field or extracting characters."""
    return unescape(re.sub(r"<[^>]*>", "", value))


def _analyze_kanji(col, config):
    """Read-only collection scan. Runs on Anki's collection worker thread.

    Scan the two selected decks once instead of searching the kanji deck
    separately for every encountered character. Note IDs are used because
    tags belong to notes, not cards.
    """
    vocab_card_ids = col.find_cards('"deck:' + config["vocab_deck"] + '" is:review')
    vocab_note_ids = {col.get_card(cid).nid for cid in vocab_card_ids}

    kanji_card_ids = col.find_cards('"deck:' + config["kanji_deck"] + '"')
    kanji_note_ids = {col.get_card(cid).nid for cid in kanji_card_ids}
    # A single kanji can have multiple matching notes. Preserve all of them.
    kanji_index = {}
    for nid in kanji_note_ids:
        note = col.get_note(nid)
        field_value = _plain_text(note[config["kanji_field"]]).strip()
        if field_value and KANJI_PATTERN.fullmatch(field_value):
            kanji_index.setdefault(field_value, []).append((nid, note))

    words = []
    pending = []
    seen_chars = set()
    for nid in sorted(vocab_note_ids):
        word = _plain_text(col.get_note(nid)[config["vocab_field"]])
        words.append(word)
        pending.extend(KANJI_PATTERN.findall(word))

    matches = set()
    matching_characters = set()
    components_field = config["components_field"]
    while pending:
        character = pending.pop()
        if character in seen_chars:
            continue
        seen_chars.add(character)
        entries = kanji_index.get(character, [])
        if entries:
            matching_characters.add(character)
        for nid, note in entries:
            matches.add(nid)
            if components_field != "-":
                pending.extend(KANJI_PATTERN.findall(_plain_text(note[components_field])))

    return {
        "vocab_ids": sorted(vocab_note_ids),
        "kanji_ids": sorted(matches),
        "words": words,
        "characters": sorted(matching_characters),
    }


def _tag_notes(col, result):
    """One Anki-native undo action for both kinds of tags.

    bulk_add() is an undoable collection operation. The custom entry merges
    both bulk additions so Ctrl+Z undoes all changes from this run together.
    """
    undo_id = col.add_custom_undo_entry("Tag kanji from review vocabulary")
    if result["vocab_ids"]:
        col.tags.bulk_add(result["vocab_ids"], "kanjisearched")
    if result["kanji_ids"]:
        col.tags.bulk_add(result["kanji_ids"], "kanjitagged")
    return col.merge_undo_entries(undo_id)


def tag_kanji():
    """Preview review-vocabulary matches, then add tags after confirmation.

    Never change the suspension or scheduling of any card.
    """
    try:
        config = {
            "vocab_deck": mw.col.conf.get_immutable("kanji_unlock_addon_vocab_deck"),
            "kanji_deck": mw.col.conf.get_immutable("kanji_unlock_addon_kanji_deck"),
            "vocab_field": mw.col.conf.get_immutable("kanji_unlock_addon_vocab_field"),
            "kanji_field": mw.col.conf.get_immutable("kanji_unlock_addon_kanji_field"),
            "components_field": mw.col.conf.get_immutable("kanji_unlock_addon_components_field"),
        }
    except (KeyError, TypeError, AttributeError):
        showInfo("Please configure the vocabulary and kanji decks first using Tools > Kanji Tagger.")
        return

    if not validate_configuration(config):
        return

    def show_preview(result):
        dialog = QDialog(mw)
        dialog.setWindowTitle("Kanji Tagger: preview")
        dialog.setWindowModality(Qt.WindowModality.WindowModal)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel(
            f'Review vocabulary notes: {len(result["vocab_ids"])}\n'
            f'Matching kanji: {len(result["characters"])}\n'
            f'Kanji notes to tag: {len(result["kanji_ids"])}\n\n'
            'Only tags will be added. Cards will not be suspended or unsuspended.'
        ))
        columns = QHBoxLayout()
        for title, values in (("Review words", result["words"]),
                              ("Matching kanji", result["characters"])):
            panel = QVBoxLayout()
            panel.addWidget(QLabel(title))
            display = QPlainTextEdit()
            display.setReadOnly(True)
            display.setPlainText("\n".join(values))
            panel.addWidget(display)
            columns.addLayout(panel)
        layout.addLayout(columns)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Apply tags")
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if not dialog.exec():
            return
        if not result["vocab_ids"] and not result["kanji_ids"]:
            showInfo("No review vocabulary notes or matching kanji were found.")
            return
        CollectionOp(parent=mw, op=lambda col: _tag_notes(col, result)).success(
            lambda changes: showInfo(
                f'Tag operation complete.\n'
                f'Vocabulary notes examined: {len(result["vocab_ids"])}\n'
                f'Matching kanji notes: {len(result["kanji_ids"])}\n\n'
                'Use Anki Undo to reverse this operation.'
            )
        ).run_in_background()

    QueryOp(parent=mw, op=lambda col: _analyze_kanji(col, config),
            success=show_preview).with_progress().run_in_background()


def clear_saved_conf():
    mw.col.conf.remove("kanji_unlock_addon_vocab_deck")
    mw.col.conf.remove("kanji_unlock_addon_kanji_deck")
    mw.col.conf.remove("kanji_unlock_addon_vocab_field")
    mw.col.conf.remove("kanji_unlock_addon_kanji_field")
    mw.col.conf.remove("kanji_unlock_addon_components_field")


def create_menu(*args, **kwargs):
    # Actions are tag-only: no card suspension or scheduling modifications.
    actionUnsuspend = QAction("Tag kanji from review vocabulary", mw)
    actionSetDecks = QAction("Configure vocabulary/kanji decks", mw)
    actionRemoveConf = QAction("Clear saved deck configuration", mw)

    # set them to call function when clicked
    actionUnsuspend.triggered.connect(tag_kanji)
    actionSetDecks.triggered.connect(set_decks)
    actionRemoveConf.triggered.connect(clear_saved_conf)

    kanji_unlock_addon_menu = QMenu("Kanji Tagger", mw)
    mw.form.menuTools.addMenu(kanji_unlock_addon_menu)

    # and add it to the tools menu
    kanji_unlock_addon_menu.addAction(actionUnsuspend)
    kanji_unlock_addon_menu.addAction(actionSetDecks)
    kanji_unlock_addon_menu.addAction(actionRemoveConf)

gui_hooks.main_window_did_init.append(create_menu)

