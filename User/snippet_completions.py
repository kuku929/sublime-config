"""
Author : Krutarth Patel
Desc.  : Only shows the snippet completions
         make sure to disable autocomplete
"""
from typing import List, Tuple
import sublime
import sublime_plugin
import xml.etree.ElementTree as ET
import json
import html
import asyncio
import itertools

class AutoSnippetPopupListener(sublime_plugin.EventListener):

    def gather_completion_snippets(self, view: sublime.View):
        # completions = sublime.find_resources("*.sublime-completions")
        completions = ["Packages/User/Snippets/cpp.sublime-completions"]
        if(len(view.sel()) == 0):
            return
        pt = view.sel()[0].begin()
        prefix = view.substr(view.word(pt))
        for file in completions:
            try:
                raw = sublime.load_resource(file)
                content = json.loads(raw)

                scope_elem = content["scope"]
                if scope_elem is not None:
                    if view.match_selector(pt, "comment"):
                        continue
                    if not view.match_selector(pt, scope_elem.strip()):
                        continue
                for completion in content["completions"]:
                    if completion["kind"][0] == "snippet":
                        trigger_elem = completion["trigger"]
                        if trigger_elem is None:
                            continue
                        trigger = trigger_elem.strip()

                        if not prefix or not trigger.startswith(prefix):
                            continue

                        desc = ""
                        try:
                            desc = completion["kind"][2]
                        except:
                            desc = "(no description)"
                        yield (html.escape(trigger), html.escape(desc))

            except Exception as e:
                print(file, e)
                continue


    def gather_snippets(self, view: sublime.View):
        pt = view.sel()[0].begin()
        prefix = view.substr(view.word(pt))
        snippets = sublime.find_resources("*.sublime-snippet")
        for snippet_file in snippets:
            try:
                content = sublime.load_resource(snippet_file)
                root = ET.fromstring(content)
                scope_elem = root.find("scope")
                if scope_elem is not None:
                    if view.match_selector(pt, "comment"):
                        continue
                    if not view.match_selector(pt, scope_elem.text.strip()):
                        continue

                trigger_elem = root.find("tabTrigger")
                if trigger_elem is None:
                    continue
                trigger = trigger_elem.text.strip()

                if not prefix or not trigger.startswith(prefix):
                    continue
                desc_elem = root.find("description")
                desc = desc_elem.text.strip() if desc_elem is not None else "(no description)"
                yield (html.escape(trigger), html.escape(desc))
            except Exception:
                continue
        yield from self.gather_completion_snippets(view)


    def on_selection_modified_async(self, view: sublime.View):
        # Only run for real text buffers, skip things like console or widgets
        if not view.match_selector(0, "source, text"):
            view.hide_popup()
            return

        if view.is_read_only() or view.is_auto_complete_visible():
            view.hide_popup()
            return

        # Don't show in Vintage normal mode
        if view.settings().get("command_mode", False):
            view.hide_popup()
            return

        items, items2 = itertools.tee(self.gather_snippets(view))

        try:
            next(items2)
        except StopIteration:
            view.hide_popup()
            return

        html_content = """
        <body id="show-scope">
            <style>
                h1 {{
                    font-size: 1.1rem;
                    font-weight: 500;
                    margin: 0 0 0.5em 0;
                    font-family: system;
                }}
                p {{
                    margin-top: 0;
                }}
                ul.snippet-list {{
                    list-style: none;
                    padding-left: 1em;
                    margin: 0;
                }}
                ul.snippet-list li {{
                    font-weight: normal;
                    font-style: italic;
                    font-size: 1.0rem;
                    margin: 0.2em 0;
                    color: var(--foreground);
                }}
                span.nums {{
                    display: inline-block;
                    text-align: right;
                    width: %dem;
                    color: color(var(--foreground) a(0.8));
                }}
                span.context {{
                    padding-left: 0.5em;
                }}
            </style>
            <h1>Snippets</h1>
            <ul class="snippet-list">
                {}
            </ul>
        </body>
        """.format(
            "\n".join(f"<li>{t} — {d}</li>" for (t, d) in items)
        )

        pt = view.sel()[0].begin()
        if view.is_valid():
            view.show_popup(
                html_content,
                flags=sublime.HIDE_ON_MOUSE_MOVE_AWAY,
                location=pt,
                max_width=500,
                max_height=400
        )
