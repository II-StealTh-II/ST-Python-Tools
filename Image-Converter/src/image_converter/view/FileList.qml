// 변환할 파일 목록: 끌어다 놓기, 다중 선택(클릭, Ctrl·Shift+클릭, Ctrl+A), Enter로 열기, Delete로 제거, 우클릭 메뉴
import QtQuick
import QtQuick.Controls

Rectangle {
    id: root

    required property var vm

    readonly property int confirmOpenCount: 10 // 이보다 많은 파일을 한꺼번에 열 때는 먼저 확인한다
    readonly property var files: vm.files
    property var selectedPaths: []
    property string anchorPath // Shift+클릭 범위의 시작

    signal openFoldersRequested(urls: var)

    // 목록에서 빠진 파일은 선택에서도 뺀다
    onFilesChanged: selectedPaths = selectedPaths.filter(path => files.some(file => file.path === path))

    function select(index, modifiers) {
        const path = files[index].path
        const anchor = files.findIndex(file => file.path === anchorPath)
        if ((modifiers & Qt.ShiftModifier) && anchor >= 0) {
            selectedPaths = files.slice(Math.min(anchor, index), Math.max(anchor, index) + 1).map(file => file.path)
            return
        }
        anchorPath = path
        if (!(modifiers & Qt.ControlModifier))
            selectedPaths = [path]
        else if (selectedPaths.includes(path))
            selectedPaths = selectedPaths.filter(selected => selected !== path)
        else
            selectedPaths = [...selectedPaths, path]
    }

    function selectedFiles() {
        return files.filter(file => selectedPaths.includes(file.path))
    }

    function openFiles(targets) {
        targets.filter(file => !Qt.openUrlExternally(file.url)).forEach(file => vm.reportOpenFailure(file.name))
    }

    function removeSelected() {
        if (!vm.busy && selectedPaths.length > 0)
            vm.removePaths(selectedPaths)
    }

    function openSelected() {
        if (selectedPaths.length > confirmOpenCount)
            confirmOpenDialog.open()
        else
            openFiles(selectedFiles())
    }

    // 키보드 포커스는 ListView가 아니라 여기서 받는다. ListView가 받으면 첫 항목이 선택된 것처럼 그려진다
    Keys.onReturnPressed: root.openSelected()
    Keys.onEnterPressed: root.openSelected()
    Keys.onPressed: event => {
        if (event.matches(StandardKey.SelectAll)) {
            root.selectedPaths = root.files.map(file => file.path)
            event.accepted = true
        }
    }

    Keys.onDeletePressed: removeSelected()

    radius: 6
    color: "transparent"
    border.width: dropArea.containsDrag ? 2 : 1
    border.color: dropArea.containsDrag ? palette.highlight : palette.mid

    Menu {
        id: fileMenu
        readonly property string countText: root.selectedPaths.length > 1 ? ` (${root.selectedPaths.length}개)` : ""
        MenuItem { text: `열기${fileMenu.countText}`; onTriggered: root.openSelected() }
        MenuItem {
            text: "폴더 열기"
            onTriggered: root.openFoldersRequested([...new Set(root.selectedFiles().map(file => file.folderUrl))])
        }
        MenuSeparator {}
        MenuItem {
            text: `목록에서 제거${fileMenu.countText}`
            enabled: !root.vm.busy
            opacity: enabled ? 1 : 0.4
            palette.text: "#C42B1C"
            onTriggered: root.removeSelected()
        }
    }

    Dialog {
        id: confirmOpenDialog
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: 440
        modal: true
        title: `파일 ${root.selectedPaths.length}개를 모두 열까요?`
        standardButtons: Dialog.Ok | Dialog.Cancel
        onAccepted: root.openFiles(root.selectedFiles())
        Label { text: "파일마다 창이 하나씩 열릴 수 있습니다." }
    }

    DropArea {
        id: dropArea
        anchors.fill: parent
        enabled: !root.vm.busy
        onDropped: drop => root.vm.addUrls(drop.urls)
    }

    // 빈 곳을 누르면 선택을 푼다 (목록보다 아래에 있어 항목이 없는 곳의 클릭만 받는다)
    MouseArea {
        anchors.fill: parent
        onPressed: {
            root.forceActiveFocus()
            root.selectedPaths = []
        }
    }

    ListView {
        id: listView
        anchors.fill: parent
        anchors.margins: 4
        clip: true
        model: root.files
        keyNavigationEnabled: false
        acceptedButtons: Qt.NoButton // 마우스로 끌어서 움직이지 않게 한다 (휠과 스크롤 막대는 동작)
        boundsBehavior: Flickable.StopAtBounds
        ScrollBar.vertical: ScrollBar {}

        delegate: ItemDelegate {
            id: fileItem
            required property var modelData
            required property int index
            width: listView.width
            focusPolicy: Qt.NoFocus
            text: modelData.name
            highlighted: root.selectedPaths.includes(modelData.path)
            ToolTip.visible: hovered && !fileMenu.visible
            ToolTip.text: `${modelData.path}\n더블클릭하면 파일을 엽니다`
            ToolTip.delay: 600

            MouseArea {
                anchors.fill: parent
                acceptedButtons: Qt.LeftButton | Qt.RightButton
                onClicked: mouse => {
                    root.forceActiveFocus()
                    if (mouse.button === Qt.LeftButton) {
                        root.select(fileItem.index, mouse.modifiers)
                        return
                    }
                    if (!fileItem.highlighted) // 선택한 파일 위에서 우클릭하면 선택을 유지한다
                        root.select(fileItem.index, Qt.NoModifier)
                    fileMenu.popup()
                }
                onDoubleClicked: mouse => {
                    if (mouse.button !== Qt.LeftButton)
                        return
                    if (mouse.modifiers & (Qt.ControlModifier | Qt.ShiftModifier)) // 빠르게 이어진 선택 클릭
                        root.select(fileItem.index, mouse.modifiers)
                    else
                        root.openFiles([fileItem.modelData])
                }
            }

            Row {
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                ToolButton {
                    text: "▲"
                    visible: root.vm.options.merging
                    enabled: !root.vm.busy && fileItem.index > 0
                    onClicked: root.vm.move(fileItem.index, -1)
                }
                ToolButton {
                    text: "▼"
                    visible: root.vm.options.merging
                    enabled: !root.vm.busy && fileItem.index < listView.count - 1
                    onClicked: root.vm.move(fileItem.index, 1)
                }
                ToolButton {
                    text: "✕"
                    enabled: !root.vm.busy
                    onClicked: root.vm.removeAt(fileItem.index)
                }
            }
        }
    }

    Label {
        anchors.centerIn: parent
        visible: listView.count === 0
        horizontalAlignment: Text.AlignHCenter
        text: "이미지나 PDF를 여기에 끌어다 놓으세요\n또는 [파일 추가…]를 누르세요"
        opacity: 0.6
    }
}
