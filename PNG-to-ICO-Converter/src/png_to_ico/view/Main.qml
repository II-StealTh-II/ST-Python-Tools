// 메인 창: 파일 목록(끌어다 놓기), 저장 위치, 진행 상황 표시
import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts

ApplicationWindow {
    id: window

    required property var vm
    required property string appName
    required property string appVersion

    readonly property int maxFoldersToOpen: 5 // 탐색기 창이 한꺼번에 너무 많이 열리지 않도록 제한

    title: `${appName} v${appVersion}`
    width: 620
    height: 720
    minimumWidth: width
    maximumWidth: width
    minimumHeight: height
    maximumHeight: height
    visible: true

    onClosing: vm.shutdown()

    Connections {
        target: window.vm
        function onConversionFinished(urls) {
            if (!openAfter.checked)
                return
            urls.slice(0, window.maxFoldersToOpen).forEach(u => Qt.openUrlExternally(u))
        }
    }

    FileDialog {
        id: fileDialog
        title: "변환할 PNG 파일 선택"
        fileMode: FileDialog.OpenFiles
        nameFilters: ["PNG 이미지 (*.png)"]
        onAccepted: window.vm.addUrls(selectedFiles)
    }

    FolderDialog {
        id: folderDialog
        title: "저장할 폴더 선택"
        onAccepted: window.vm.setOutputRoot(selectedFolder)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 14

        // 머리글
        ColumnLayout {
            spacing: 2
            Label {
                text: window.appName
                font.pixelSize: 24
                font.weight: Font.DemiBold
            }
            Label {
                text: "PNG 이미지를 여러 해상도가 담긴 선명한 아이콘(.ico)으로 바꿉니다"
                opacity: 0.7
            }
        }

        // 파일 목록 카드
        Frame {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.preferredHeight: 3
            padding: 12

            ColumnLayout {
                anchors.fill: parent
                spacing: 8

                RowLayout {
                    Label {
                        text: `변환할 PNG · ${window.vm.files.length}개`
                        font.weight: Font.DemiBold
                        Layout.fillWidth: true
                    }
                    Button {
                        text: "모두 지우기"
                        flat: true
                        enabled: !window.vm.busy && window.vm.files.length > 0
                        onClicked: window.vm.clearFiles()
                    }
                    Button {
                        text: "파일 추가…"
                        enabled: !window.vm.busy
                        onClicked: fileDialog.open()
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    radius: 6
                    color: "transparent"
                    border.width: dropArea.containsDrag ? 2 : 1
                    border.color: dropArea.containsDrag ? palette.highlight : palette.mid

                    DropArea {
                        id: dropArea
                        anchors.fill: parent
                        enabled: !window.vm.busy
                        onDropped: drop => window.vm.addUrls(drop.urls)
                    }

                    ListView {
                        id: fileList
                        anchors.fill: parent
                        anchors.margins: 4
                        clip: true
                        model: window.vm.files
                        ScrollBar.vertical: ScrollBar {}

                        delegate: ItemDelegate {
                            required property var modelData
                            required property int index
                            width: fileList.width
                            text: modelData.name
                            ToolTip.visible: hovered
                            ToolTip.text: modelData.path
                            ToolTip.delay: 600

                            ToolButton {
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                text: "✕"
                                enabled: !window.vm.busy
                                onClicked: window.vm.removeAt(index)
                            }
                        }
                    }

                    Label {
                        anchors.centerIn: parent
                        visible: fileList.count === 0
                        horizontalAlignment: Text.AlignHCenter
                        text: "PNG 파일을 여기에 끌어다 놓으세요\n또는 [파일 추가…]를 누르세요"
                        opacity: 0.6
                    }
                }
            }
        }

        // 설정 카드
        Frame {
            Layout.fillWidth: true
            padding: 12

            GridLayout {
                anchors.fill: parent
                columns: 2
                columnSpacing: 16
                rowSpacing: 8

                Label {
                    text: "포함 크기"
                    opacity: 0.7
                    Layout.alignment: Qt.AlignTop
                    Layout.topMargin: 8
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 4
                    Flow {
                        Layout.fillWidth: true
                        spacing: 2
                        Repeater {
                            model: window.vm.availableSizes
                            CheckBox {
                                required property int modelData
                                text: modelData
                                checked: window.vm.selectedSizes.includes(modelData)
                                enabled: !window.vm.busy
                                onToggled: window.vm.setSizeSelected(modelData, checked)
                            }
                        }
                    }
                    RowLayout {
                        spacing: 4
                        Button { text: "기본(16~256)"; flat: true; enabled: !window.vm.busy; onClicked: window.vm.selectSizePreset("default") }
                        Button { text: "모두(16~512)"; flat: true; enabled: !window.vm.busy; onClicked: window.vm.selectSizePreset("all") }
                        Button { text: "모두 해제"; flat: true; enabled: !window.vm.busy; onClicked: window.vm.selectSizePreset("none") }
                        Label {
                            text: window.vm.selectedSizes.length === 0 ? "크기를 하나 이상 고르세요" : ""
                            color: "#C42B1C"
                        }
                    }
                }

                Label { text: "저장 위치"; opacity: 0.7 }
                RowLayout {
                    Layout.fillWidth: true
                    Label {
                        text: window.vm.outputRoot || "PNG와 같은 폴더 (<파일명>.ico)"
                        elide: Text.ElideMiddle
                        Layout.fillWidth: true
                    }
                    Button {
                        text: "기본값"
                        flat: true
                        visible: window.vm.outputRoot !== ""
                        enabled: !window.vm.busy
                        onClicked: window.vm.resetOutputRoot()
                    }
                    Button {
                        text: "폴더 지정…"
                        enabled: !window.vm.busy
                        onClicked: folderDialog.open()
                    }
                }

                Item { width: 1; height: 1 }
                CheckBox {
                    id: openAfter
                    text: "변환이 끝나면 결과 폴더 열기"
                    checked: true
                    enabled: !window.vm.busy
                }
            }
        }

        // 실행
        RowLayout {
            spacing: 10
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 2
                Label {
                    text: window.vm.busy || window.vm.progressTotal > 0
                          ? `${window.vm.progressDone} / ${window.vm.progressTotal}`
                          : "대기 중"
                    opacity: 0.7
                }
                ProgressBar {
                    Layout.fillWidth: true
                    from: 0
                    to: Math.max(window.vm.progressTotal, 1)
                    value: window.vm.progressDone
                }
            }
            Button {
                text: "취소"
                enabled: window.vm.busy
                onClicked: window.vm.cancel()
            }
            Button {
                text: "변환 시작"
                highlighted: true
                enabled: !window.vm.busy && window.vm.files.length > 0 && window.vm.selectedSizes.length > 0
                onClicked: window.vm.start()
            }
        }

        // 결과 로그
        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.preferredHeight: 2
            TextArea {
                readOnly: true
                wrapMode: TextEdit.Wrap
                verticalAlignment: TextEdit.AlignTop
                text: window.vm.log
                placeholderText: "변환 결과가 여기에 표시됩니다"
            }
        }
    }
}
