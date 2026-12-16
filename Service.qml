import QtQuick
import Quickshell

Item {
    id: root

    readonly property string launchScript:
        decodeURIComponent(
            Qt.resolvedUrl("launch.sh")
                .toString()
                .replace(/^file:\/\//, "")
        )

    Component.onCompleted: {
        Quickshell.execDetached([
            "bash", root.launchScript, "--register"
        ]);
    }

    Component.onDestruction: {
        Quickshell.execDetached([
            "bash", root.launchScript, "--unregister"
        ]);
    }
}