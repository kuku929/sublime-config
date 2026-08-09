import sublime
import sublime_plugin

class SmartHelpCommand(sublime_plugin.EventListener):
    def on_query_context(self, 
        view: sublime.View, 
        key: str, 
        operator, 
        operand: str, 
        match_all: bool):
        # Check for signature help availability
        if key == "lsp.signature_help_available":
            view.run_command("lsp_signature_help_show")
            return True
        elif key == "lsp.session_with_capability" and operand == "hoverProvider":
            view.run_command("lsp_hover")
            return True
        return False
