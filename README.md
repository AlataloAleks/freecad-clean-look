# Clean look for FreeCAD

A calm, dark FreeCAD with more room for the model. Two thin rows at the top, workbenches as tabs,
and the model tree and the task panel float over the 3D view.

It uses only what FreeCAD itself has for this: a preference pack, a theme, stylesheets, overlay panels and
the toolbar layout. There is no code running in the background and nothing in FreeCAD is patched.
Inspired by AstoCAD, not connected with it.

**The colours, the styles and the small images are based on [OpenTheme](https://github.com/obelisk79/OpenTheme) by Obelisk79**
(its theme OpenDark, LGPL-2.1-or-later). Thank you! We changed them, so please report problems with this look here and not there.
You do not need OpenTheme besides this, and having both does no harm. [NOTICE](NOTICE) says what comes from where.

| Before | After |
|---|---|
| ![](screenshots/before_2_partdesign.png) | ![](screenshots/after_2_partdesign.png) |
| ![](screenshots/before_4_task.png) | ![](screenshots/after_4_task.png) |
| ![](screenshots/before_5_sketcher.png) | ![](screenshots/after_5_sketcher.png) |

On a 1920 x 1080 screen the 3D view is 37 % larger than before.

## Install

1. Put this folder into FreeCAD's `Mod` folder. On Linux with FreeCAD 26.3 that is `~/.local/share/FreeCAD/v26-3/Mod/`:

   ```bash
   git clone https://github.com/AlataloAleks/freecad-clean-look ~/.local/share/FreeCAD/v26-3/Mod/freecad-clean-look
   ```

   On other systems: type `App.getUserAppDataDir()` in FreeCAD's Python console, `Mod` is in that folder.
2. Start FreeCAD. **Edit > Preferences > General > Theme: Clean look**, then OK.
3. Restart FreeCAD.

Your settings from before are saved in the folder `CleanLook` next to `Mod`.

### From the command line, with FreeCAD closed

```bash
python3 ~/.local/share/FreeCAD/v26-3/Mod/freecad-clean-look/tools/clean_look.py on ~/.config/FreeCAD/v26-3/user.cfg
```

It first saves a copy next to `user.cfg`, and does nothing while FreeCAD is open.

## Go back

Inside FreeCAD: **Edit > Preferences > General > Preference Packs > Clean look off > Apply**, then OK, then restart.
This puts back every setting that Clean look changed. Other settings you changed since then stay.

Or with FreeCAD closed. This puts back the whole copy, so all settings are as they were when you switched the look on:

```bash
python3 ~/.local/share/FreeCAD/v26-3/Mod/freecad-clean-look/tools/clean_look.py back ~/.config/FreeCAD/v26-3/user.cfg
```

Go back first, then delete the folder from `Mod`. FreeCAD's own Revert button is not a safe way back: it was greyed out
after a restart.

## Good to know

- **Hide or show the tree: Ctrl+Left.** The task panel: Ctrl+Right. (View > Overlay Docked Panel.)
  View > Panels > Model does nothing while the panel floats. FreeCAD does that with every floating panel.
- **The empty part of the tree panel is not in the way:** clicks and the mouse wheel go to the model below.
- **Properties** show at the bottom left when something is selected.
- **Over a spreadsheet** FreeCAD hides the tree. Ctrl+Left shows it.
- **Other workbenches** (BIM, Draft, FEM, Mesh, Spreadsheet, Surface and so on) are in the green **+** next to the tabs.
  Workbenches of add-ons get a tab.
- **Hidden toolbars** come back with View > Toolbars. Their tools are also in the menus: Part, Group, Link and VarSet in
  Edit and its submenus, What's This in Help, macros in Macro.
- **Suggestions** (the small box on the right without a task) are FreeCAD's Suggested Actions. They can be switched off in
  Preferences > Display > UI, but FreeCAD 26.3 then shows all 16 groups at once in a new Part Design document and after
  closing a sketch. That is why the pack leaves them on.

## What it changes

[SETTINGS.md](SETTINGS.md) has every setting with its value. In short:

- icons 20 px in the toolbars and 18 px in the menu row
- workbench selector as tabs, with the order Assembly, Part Design, Sketcher, Part, CAM, TechDraw
- File, Edit and View tools and the tabs in the menu row; Clipboard, Macro, Individual Views, Structure and Help toolbars hidden
- all toolbars of Part Design, Sketcher, Assembly and Part in one row
- Model panel floating on the left, Tasks on the right
- tree without header, scroll bar and second column, and with a dark label behind each name
- one flat background colour in the 3D view (`#35383C`)
- theme and stylesheets
- colours of the 3D view, sketcher, editor and so on: 81 from OpenTheme, 17 from FreeCAD's own theme FreeCAD Dark. If you have set
  such colours yourself, they change, and "Clean look off" brings them back.
- The colour of new parts and their edges is the one of FreeCAD Dark (grey with black edges), because FreeCAD saves it in your
  files. OpenTheme has light edges.

FreeCAD itself also writes about 450 default values into its settings the first time its preferences are closed with OK. That is
normal and has nothing to do with this pack.

Not changed: navigation style, units, shortcuts, language, sketch behaviour, drawing quality, fonts, start page, recent files, colours
of the parts in your files. OpenTheme's own packs also set some of these; this one does not.

## Limits

- **The title bar of the window stays.** AstoCAD puts the window buttons into the tab row; that is built into their
  program and no setting in FreeCAD does it.
- The menus stay as words in the first row. FreeCAD has no setting for one application button.
- **Screens:** tested at 1920 x 1080, 1366 x 768 and 3840 x 2160 with scale 2. On the small one, some toolbars and the menu end in
  a **>>** button that holds the rest. At 1920 only Draft has one.
- **Versions: tested only with FreeCAD 26.3 on Linux.** 1.0 and 1.1 are not tested. OpenTheme says that its current files
  need a version with style parameters, and has a separate branch for older ones. So expect wrong or missing colours there.
- For a newer OpenTheme: `tools/make_theme.py <its folder>` and `tools/make_cfg.py <its folder>` make the files again. Our own rules are
  in `tools/additions.qss` and `tools/overlay-additions.qss`.
- FreeCAD 26.3 can crash when the combined Model panel is switched to separate Tree and Property panels
  while a document is open. The pack does not touch that setting.

## Tests

`tests/hidden_freecad.sh <script.py>` runs a script in a FreeCAD on its own invisible screen with its own settings (Linux, KWin and Xwayland).

| Script | What it checks |
|---|---|
| `apply_dialog.py` | on and off in the preferences window (`LOOK_ARG=on`, `ok`, `off`) |
| `check_look.py` | one row in every workbench, tabs, floating panels, after a restart |
| `test_mouse.py` | real mouse clicks go through the empty panel and select names in the tree |
| `test_theme.py` | readable tabs, lists, solver messages and drawing fields in the sketcher; a normal task fits |
| `test_panels.py` | every panel and toolbar can be opened; spreadsheet and drawing |
| `test_tryout.py` | with the add-on Try out |
| `test_speed.py` | time per frame with 1200 parts |
| `make_pictures.py` | the pictures in `screenshots` |

## Licence

LGPL-2.1-or-later, see [LICENSE](LICENSE). Parts from OpenTheme and FreeCAD have the same licence, see [NOTICE](NOTICE) and
[LICENSE.OpenTheme](LICENSE.OpenTheme).
