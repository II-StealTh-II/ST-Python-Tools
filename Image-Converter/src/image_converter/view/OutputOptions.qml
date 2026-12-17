// 파일 이름 규칙과 저장 위치를 고르는 영역
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

GridLayout {
    id: root

    required property var output
    required property string preview // 첫 파일의 결과 이름
    required property bool canOpenFolder
    required property int labelWidth // 바깥 설정과 열을 맞추기 위한 이름 칸 너비

    signal openFolderRequested
    signal chooseFolderRequested

    columns: 2
    columnSpacing: 16
    rowSpacing: 8

    Label { text: "파일 이름"; opacity: 0.7; Layout.preferredWidth: root.labelWidth }
    RowLayout {
        spacing: 2
        TextField {
            id: patternField
            Layout.fillWidth: true
            text: root.output.pattern
            onTextEdited: root.output.pattern = text
        }
        Repeater {
            model: root.output.tokens
            Button {
                required property string modelData
                text: modelData
                flat: true
                leftPadding: 2
                rightPadding: 2
                Layout.preferredWidth: 60 // 기본 너비는 넓어서 입력 칸이 좁아진다
                onClicked: {
                    patternField.insert(patternField.cursorPosition, modelData)
                    root.output.pattern = patternField.text
                }
            }
        }
    }

    Item { width: 1; height: 1 }
    Label {
        text: root.output.problem || `결과: ${root.preview}`
        color: root.output.problem ? "#C42B1C" : palette.windowText
        opacity: root.output.problem ? 1 : 0.7
        elide: Text.ElideMiddle
        Layout.fillWidth: true
    }

    Label { text: "저장 위치"; opacity: 0.7 }
    RowLayout {
        ComboBox {
            Layout.preferredWidth: 128
            model: root.output.locations
            currentIndex: root.output.locationIndex
            onActivated: index => {
                root.output.locationIndex = index
                if (root.output.isCustom && root.output.customFolder === "")
                    root.chooseFolderRequested()
            }
        }
        TextField {
            visible: !root.output.isCustom
            Layout.fillWidth: true
            text: root.output.subfolder
            placeholderText: "폴더 이름"
            onTextEdited: root.output.subfolder = text
        }
        Item { visible: root.output.isCustom; Layout.fillWidth: true }
        Button {
            text: "폴더 열기"
            enabled: root.canOpenFolder
            onClicked: root.openFolderRequested()
        }
        Button {
            text: "폴더 지정…"
            onClicked: root.chooseFolderRequested()
        }
    }

    Item { visible: folderLabel.visible; width: 1; height: 1 }
    Label {
        id: folderLabel
        visible: root.output.isCustom && root.output.customFolder !== ""
        text: root.output.customFolder
        opacity: 0.7
        elide: Text.ElideMiddle
        Layout.fillWidth: true
    }
}
