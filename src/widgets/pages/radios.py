# radios.py

from gi.repository import Gtk, Adw, GLib
from ..song import SongRow
import re, threading

@Gtk.Template(resource_path='/com/jeffser/Nocturne/pages/radios.ui')
class RadiosPage(Adw.NavigationPage):
    __gtype_name__ = 'NocturneRadiosPage'

    main_stack = Gtk.Template.Child()
    add_radio_el = Gtk.Template.Child()
    fav_filter_el = Gtk.Template.Child()
    search_entry_el = Gtk.Template.Child()
    list_el = Gtk.Template.Child()

    def load(self):
        # call in different thread
        integration = Gtk.Application.get_default().get_property('integration')
        self.add_radio_el.set_visible('readonly-radios' not in integration.limitations)
        self.fav_filter_el.set_visible('no-favorite-radio' not in integration.limitations)

        if len(list(self.list_el)) <= 1:
            GLib.idle_add(self.main_stack.set_visible_child_name, 'loading')
            radios = integration.getInternetRadioStations()
            GLib.idle_add(self.reset)
            for id in radios:
                GLib.idle_add(self.list_el.append, SongRow(id))
            GLib.idle_add(self.update_visibility)

    def reload(self):
        self.reset()
        self.load()

    def reset(self):
        GLib.idle_add(self.list_el.remove_all)

    @Gtk.Template.Callback()
    def on_search(self, search_entry):
        self.filter_rows()

    def filter_rows(self):
        query = self.search_entry_el.get_text()
        for child in list(self.list_el):
            child.set_visible(
                child.get_name() != 'GtkListBoxRow'
                and re.search(query, child.get_name(), re.IGNORECASE)
                and not (self.fav_filter_el.get_active() and not child.model.get_property('starred'))
            )
        GLib.idle_add(self.update_visibility)

    def update_visibility(self):
        for row in list(self.list_el):
            if row.get_visible():
                self.main_stack.set_visible_child_name('content')
                return
        self.main_stack.set_visible_child_name('no-content')

    @Gtk.Template.Callback()
    def get_heart_icon(self, btn, is_active):
        return "heart-filled-symbolic" if is_active else "heart-outline-thick-symbolic"

    @Gtk.Template.Callback()
    def on_fav_filter_toggled(self, button:Gtk.ToggleButton):
        self.filter_rows()
