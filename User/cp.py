import sublime, sublime_plugin, time

class CpTemplateBase(sublime_plugin.TextCommand):
  def insert_template(self, edit, command_name, snippet_path):
      print(f"{command_name} triggered")
      date = time.strftime("<%d-%m-%Y>")

      self.view.erase(edit, sublime.Region(0, self.view.size()))
      self.view.run_command(
          "insert_snippet",
          {
              "name": snippet_path,
              "DATE": date
          }
      )
      self.view.run_command("fold")
      self.view.run_command("next_field")
      self.view.run_command("show_at_center")


class CpTemplateCommand(CpTemplateBase):
    def run(self, edit):
      self.insert_template(edit, "CpTemplateCommand", "Packages/User/Snippets/cp.sublime-snippet")

class Cp23TemplateCommand(CpTemplateBase):
    def run(self, edit):
      self.insert_template(edit, "Cp23TemplateCommand", "Packages/User/Snippets/cp23.sublime-snippet")

class IicpcTemplateCommand(CpTemplateBase):
    def run(self, edit):
      self.insert_template(edit, "IicpcTemplateCommand", "Packages/User/Snippets/iicpc.sublime-snippet")
