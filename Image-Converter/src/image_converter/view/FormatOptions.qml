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
            id: formatBox
            model: root.options.formatNames
            delegate: ItemDelegate {
                required property string modelData
                required property int index
                width: ListView.view.width
                text: modelData
                enabled: !root.options.blockedFormats.includes(index) // 목록의 파일이 모두 같은 확장자
                // FluentWinUI3는 '비활성+강조' 상태의 여백이 없어 강조 막대와 글자가 겹치므로 함께 쓰지 않는다
                highlighted: enabled && formatBox.highlightedIndex === index
            }
            currentIndex: root.options.formatIndex
            onActivated: index => root.options.formatIndex = index
        }
        Label { text: "PDF 해상도"; opacity: 0.7; visible: dpiBox.visible }
        ComboBox {
            id: dpiBox
            visible: root.hasPdf && !root.options.isPdf
            model: root.options.dpiChoices
            currentIndex: root.options.dpiIndex
            onActivated: index => root.options.dpiIndex = index
        }
        CheckBox {
            visible: root.options.isPdf
            text: "PDF 하나로 합치기 (목록 순서대로)"
            checked: root.options.mergeChecked
            enabled: !root.options.mergeRequired
            onToggled: root.options.mergeChecked = checked
        }
    }

    Item { visible: problemLabel.visible; width: 1; height: 1 }
    Label {
        id: problemLabel
        visible: !root.options.valid
        text: root.options.problem
        color: "#C42B1C"
    }

    Label { text: "품질"; opacity: 0.7; visible: qualityRow.visible }
    RowLayout {
        id: qualityRow
        visible: root.options.usesQuality || root.options.canBeLossless
        spacing: 12
        Slider {
            visible: root.options.usesQuality
            enabled: !(root.options.lossless && root.options.canBeLossless)
            // 스타일이 막대를 여백과 손잡이 반지름만큼 안쪽에서 시작하므로, 막대가 다른 설정과 같은 위치에서 시작하게 당긴다
            Layout.leftMargin: -(leftPadding + handle.width / 2)
            Layout.preferredWidth: 260
            from: 10
            to: 100
            stepSize: 5
            snapMode: Slider.SnapAlways
            value: root.options.quality
            onMoved: root.options.quality = value
        }
        Label {
            visible: root.options.usesQuality
            Layout.preferredWidth: 28 // 숫자 자릿수가 바뀌어도 체크박스가 움직이지 않게 한다
            enabled: !(root.options.lossless && root.options.canBeLossless)
            text: root.options.quality
        }
        CheckBox {
            visible: root.options.canBeLossless
            text: "무손실"
            checked: root.options.lossless
            onToggled: root.options.lossless = checked
        }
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
    }
}
