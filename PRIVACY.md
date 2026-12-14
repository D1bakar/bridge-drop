# Bridge privacy policy

Bridge is a local file-transfer app: it moves files, text and links between
your own devices over your own network. It has no accounts, no telemetry, no
analytics and no cloud service.

- **What Bridge stores.** Files you send or receive, and a local history of
  transfers and snippets, are saved on the computer running Bridge. The web
  build keeps them in `backend/uploads/` and `backend/bridge.db`; the Windows
  app keeps them in `%LOCALAPPDATA%\Bridge`.
- **What leaves your device.** Only the traffic between the devices you pair,
  over your local network. Nothing is sent to the developer or to a third
  party.
- **Pairing codes.** Short-lived, single-use codes are stored locally on the
  computer running Bridge and are deleted when used or expired.
- **Deleting your data.** Remove rows in History, or delete the data folder
  (`%LOCALAPPDATA%\Bridge` on Windows). Uninstalling the app leaves your files
  in place so nothing is lost by accident.
- **Contact.** Open an issue at https://github.com/D1bakar/bridge-drop.
