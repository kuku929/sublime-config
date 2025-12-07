import sublime, sublime_plugin, time

class CpTemplateCommand(sublime_plugin.TextCommand):
    def run(self, edit):
        print("CpTemplateCommand triggered")
        date = time.strftime("<%d-%m-%Y>")
        self.view.erase(edit, sublime.Region(0, self.view.size()))
        self.view.run_command(
            "insert_snippet", 
            {
                "name": "Packages/User/Snippets/cp.sublime-snippet",
                "DATE": date
            }
        )
