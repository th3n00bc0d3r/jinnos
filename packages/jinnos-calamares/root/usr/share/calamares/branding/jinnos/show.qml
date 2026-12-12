/* JinnOS installer slideshow (Calamares slideshow API 2) */
import QtQuick 2.5
import calamares.slideshow 1.0

Presentation {
    id: presentation
    property var slides: [
        { title: "Welcome to JinnOS",
          body: "A fast, beautiful Xfce desktop built on Fedora Linux. Sit back while JinnOS is copied to your computer." },
        { title: "Fast by design",
          body: "The scx_lavd scheduler, ananicy-cpp and tuned memory and disk settings keep your desktop responsive, even under load." },
        { title: "Smooth and crafted",
          body: "Windows glide open and minimize into the top bar. Press the gold grid in the dock for the app drawer, and just type to search." },
        { title: "Jinn apps",
          body: "Jinn Blackboard turns your screen into an infinite chalkboard. The top bar shows CPU, memory and network at a glance." },
        { title: "Fedora inside",
          body: "Fedora packages and updates work as usual. Find help and report issues at github.com/th3n00bc0d3r/jinnos." },
        { title: "Made by Jinn Systems",
          body: "JinnOS is created by Muhammad Bilal. Learn more at jinn.systems." }
    ]
    property int current: 0

    Timer {
        interval: 7000; repeat: true
        running: presentation.activatedInCalamares
        onTriggered: presentation.current = (presentation.current + 1) % presentation.slides.length
    }

    Rectangle {
        anchors.fill: parent
        color: "#0a0704"
        Column {
            anchors.centerIn: parent
            width: parent.width * 0.8
            spacing: 18
            Image {
                source: "logo.png"; width: 96; height: 96
                anchors.horizontalCenter: parent.horizontalCenter
                fillMode: Image.PreserveAspectFit; smooth: true
            }
            Text {
                text: presentation.slides[presentation.current].title
                color: "#f2c96e"; font.pixelSize: 26; font.bold: true
                width: parent.width; horizontalAlignment: Text.AlignHCenter
            }
            Text {
                text: presentation.slides[presentation.current].body
                color: "#f3e2b8"; font.pixelSize: 16; wrapMode: Text.WordWrap
                width: parent.width; horizontalAlignment: Text.AlignHCenter
            }
            Row {
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: 8
                Repeater {
                    model: presentation.slides.length
                    Rectangle {
                        width: 8; height: 8; radius: 4
                        color: index === presentation.current ? "#dcac52" : "#4a3a20"
                    }
                }
            }
        }
    }

    function onActivate() { presentation.current = 0 }
    function onLeave() { }
}
