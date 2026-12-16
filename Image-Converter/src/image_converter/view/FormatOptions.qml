// 변환 포맷과, 그 포맷에 필요한 설정만 보여 주는 영역
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

GridLayout {
    id: root

    required property var options
    required property bool hasPdf
    required property int labelWidth // 바깥 설정과 열을 맞추기 위한 이름 칸 너비

    columns: 2
    columnSpacing: 16
    rowSpacing: 8

    Label { text: "변환 포맷"; opacity: 0.7; Layout.preferredWidth: root.labelWidth }
    RowLayout {
        spacing: 12
        ComboBox {
            model: root.options.formatNames
            currentIndex: root.options.formatIndex
            onActivated: index => root.options.formatIndex = index
        }
        CheckBox {
            visible: root.options.isPdf
            text: "PDF 하나로 합치기 (목록 순서대로)"
            checked: root.options.mergeChecked
            onToggled: root.options.mergeChecked = checked
        }
    }

    Label { text: "PDF 해상도"; opacity: 0.7; visible: dpiBox.visible }
    ComboBox {
        id: dpiBox
        visible: root.hasPdf && !root.options.isPdf
        model: root.options.dpiChoices
        currentIndex: root.options.dpiIndex
        onActivated: index => root.options.dpiIndex = index
    }

    Label { text: "품질"; opacity: 0.7; visible: qualityRow.visible }
    RowLayout {
        id: qualityRow
        visible: root.options.usesQuality
        Slider {
            Layout.preferredWidth: 260
            from: 10
            to: 100
            stepSize: 5
            snapMode: Slider.SnapAlways
            value: root.options.quality
            onMoved: root.options.quality = value
        }
        Label { text: root.options.quality }
    }

    Label {
        text: "포함 크기"
        opacity: 0.7
        visible: sizeColumn.visible
        Layout.alignment: Qt.AlignTop
        Layout.topMargin: 8
    }
    ColumnLayout {
        id: sizeColumn
        visible: root.options.isIco
        Layout.fillWidth: true
        spacing: 4
        Flow {
            Layout.fillWidth: true
            spacing: 2
            Repeater {
                model: root.options.availableSizes
                CheckBox {
                    required property int modelData
                    text: modelData
                    checked: root.options.selectedSizes.includes(modelData)
                    onToggled: root.options.setSizeSelected(modelData, checked)
                }
            }
        }
        RowLayout {
            spacing: 4
            Button { text: "기본(16~256)"; flat: true; onClicked: root.options.selectSizePreset("default") }
            Button { text: "모두(16~512)"; flat: true; onClicked: root.options.selectSizePreset("all") }
            Button { text: "모두 해제"; flat: true; onClicked: root.options.selectSizePreset("none") }
        }
        Label {
            visible: !root.options.valid
            text: "크기를 하나 이상 고르세요"
            color: "#C42B1C"
        }
    }
}
