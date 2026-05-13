def bind_shortcuts(root, app) -> None:
    root.bind_all("<Control-s>", lambda event: app.save_record())
    root.bind_all("<Control-l>", lambda event: app.clear_form())
    root.bind_all("<Escape>", lambda event: app.clear_status())
