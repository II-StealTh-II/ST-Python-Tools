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

    readonly property int labelWidth: 76
    readonly property int maxFoldersToOpen: 5 // 탐색기 창이 한꺼번에 너무 많이 열리지 않도록 제한

    title: `${appName} v${appVersion}`
    width: 620
    height: 790
    minimumWidth: width
    maximumWidth: width
    minimumHeight: height
    maximumHeight: height
    visible: true

    function openFolders(urls) {
        urls.slice(0, maxFoldersToOpen).forEach(u => Qt.openUrlExternally(u))
    }

    onClosing: vm.shutdown()

    Connections {
        target: window.vm
        function onConversionFinished(urls) {
            if (!openAfter.checked)
                return
            window.openFolders(urls)
        }
    }

    FileDialog {
        id: fileDialog
        title: "변환할 파일 선택"
        fileMode: FileDialog.OpenFiles
        nameFilters: window.vm.nameFilters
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
                text: "이미지와 PDF를 원하는 포맷으로 바꾸거나 PDF 하나로 합칩니다"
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
                        text: `변환할 파일 · ${window.vm.files.length}개`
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
                            ToolTip.text: `${modelData.path}\n더블클릭하면 파일을 엽니다`
                            onDoubleClicked: {
                                if (!Qt.openUrlExternally(modelData.url))
                                    window.vm.reportOpenFailure(modelData.name)
                            }
                            ToolTip.delay: 600

                            Row {
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                ToolButton {
                                    text: "▲"
                                    visible: window.vm.options.merging
                                    enabled: !window.vm.busy && index > 0
                                    onClicked: window.vm.move(index, -1)
                                }
                                ToolButton {
                                    text: "▼"
                                    visible: window.vm.options.merging
                                    enabled: !window.vm.busy && index < fileList.count - 1
                                    onClicked: window.vm.move(index, 1)
                                }
                                ToolButton {
                                    text: "✕"
                                    enabled: !window.vm.busy
                                    onClicked: window.vm.removeAt(index)
                                }
                            }
                        }
                    }

                    Label {
                        anchors.centerIn: parent
                        visible: fileList.count === 0
                        horizontalAlignment: Text.AlignHCenter
                        text: "이미지나 PDF를 여기에 끌어다 놓으세요\n또는 [파일 추가…]를 누르세요"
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

                FormatOptions {
                    Layout.columnSpan: 2
                    Layout.fillWidth: true
                    options: window.vm.options
                    hasPdf: window.vm.hasPdf
                    labelWidth: window.labelWidth
                    enabled: !window.vm.busy
                }

                OutputOptions {
                    Layout.columnSpan: 2
                    Layout.fillWidth: true
                    output: window.vm.output
                    preview: window.vm.preview
                    canOpenFolder: window.vm.canOpenFolder
                    labelWidth: window.labelWidth
                    enabled: !window.vm.busy
                    onOpenFolderRequested: window.openFolders(window.vm.prepareOutputFolders())
                    onChooseFolderRequested: folderDialog.open()
                }

                CheckBox {
                    id: openAfter
                    Layout.columnSpan: 2
                    Layout.leftMargin: window.labelWidth + 16 // 위 설정의 값 열에 맞춘다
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
                enabled: !window.vm.busy && window.vm.files.length > 0 && window.vm.options.valid && window.vm.output.problem === ""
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
