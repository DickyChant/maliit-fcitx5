property variant event_handler: dispatcher
    property bool compact: bridge.compactSize()
    SystemPalette { id: systemColors }
    QtObject {
        id: surface
        readonly property bool dark: systemColors.window.hslLightness < 0.5
        readonly property color deck: dark ? "#161d29" : "#dfe6ef"
        readonly property color keycap: dark ? "#364255" : "#ffffff"
        readonly property color functionKey: dark ? "#263346" : "#c7d3e2"
        readonly property color edge: dark ? "#101621" : "#a9b7ca"
        readonly property color ink: dark ? "#f0f5ff" : "#172944"
        readonly property color hint: dark ? "#c3cee0" : "#516581"
        readonly property color accent: "#205ecb"
        readonly property color pressed: "#164899"
        readonly property color blueText: dark ? "#bfdbff" : "#1749a3"
        readonly property color tint: dark ? "#233e65" : "#c3d8ff"
    }
    property bool backendReady: false
    property string method: "keyboard-us"
    readonly property var nativeMethod: ({"id":"keyboard-us", "label":"EN", "name":"English", "space":"English"})
    property var engines: []
    property bool choosing: false
    readonly property var currentMethod: engines.find(function(item) {
        return item.id === method
    }) || nativeMethod
    readonly property var tabs: {
        var visible = [nativeMethod]
        for (var i = 0; i < engines.length && visible.length < 3; ++i)
            if (engines[i].enabled) visible.push(engines[i])
        if (method !== "keyboard-us" && !visible.some(function(item) { return item.id === method })) {
            if (visible.length === 3) visible.pop()
            visible.push(currentMethod)
        }
        return visible
    }
    property var suggestions: ({})
    // Maliit maps terminals to CustomContentType. Hidden fields are checked
    // on each key and reply in the bridge, independently of this layout hint.
    property bool textLayout: Keyboard.contentType === 0 || Keyboard.contentType === 5
    property bool useEngine: backendReady && method !== "keyboard-us" && textLayout

    function resetComposition() {
        choosing = false
        repeatDelete.stop()
        // The initial show can precede the client's content hints. Check the
        // current hint again on every key and every reply in the bridge.
        bridge.reset(useEngine && MaliitGeometry.shown ? method : "keyboard-us")
    }
    function selectMethod(name) {
        method = name
        resetComposition()
    }
    Connections {
        target: MaliitGeometry
        function onShownChanged() { fullScreenItem.resetComposition() }
    }
    Connections {
        target: Keyboard
        function onContentTypeChanged() { fullScreenItem.resetComposition() }
    }
    FcitxBridge {
        id: bridge
        Component.onCompleted: start(Keyboard)
        onMethodsChanged: {
            engines = entries
            if (method !== "keyboard-us" && currentMethod.id !== method)
                selectMethod("keyboard-us")
        }
        onAvailable: {
            backendReady = value
            if (!value) {
                method = "keyboard-us"
                engines = []
            }
            resetComposition()
        }
        onPanel: suggestions = data
    }
    Timer {
        id: repeatDelete
        interval: 420
        repeat: true
        onTriggered: { interval = 70; bridge.key(0xff08) }
    }
    QtObject {
        id: dispatcher
        property var special: ({"space": 32, "return": 0xff0d, "left": 0xff51,
                                "up": 0xff52, "right": 0xff53, "down": 0xff54})
        function onKeyPressed(label, action) {
            if (useEngine && !bridge.allowed()) selectMethod("keyboard-us")
            if (action === "backspace" && useEngine && bridge.allowed()) {
                bridge.key(0xff08)
                repeatDelete.interval = 420
                repeatDelete.restart()
            } else {
                MaliitEventHandler.onKeyPressed(label, action || "")
            }
        }
        function onKeyReleased(label, action) {
            if (action === "backspace" && repeatDelete.running) {
                repeatDelete.stop()
                return
            }
            if (useEngine && bridge.allowed()) {
                if (special[action] !== undefined) {
                    bridge.key(special[action])
                    return
                }
                if (!action && label.length === 1 && label.charCodeAt(0) < 127) {
                    bridge.key(label.charCodeAt(0))
                    return
                }
            }
            MaliitEventHandler.onKeyReleased(label, action || "")
        }
    }
