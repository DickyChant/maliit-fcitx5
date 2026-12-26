// Qt 5 QML extension for the Debian Maliit Keyboard 2.3 view.
#include <QQmlExtensionPlugin>
#include <QQmlEngine>
#include <QJsonDocument>
#include <QJsonObject>
#include <QKeyEvent>
#include <QPointer>
#include <QProcess>
#include <QSettings>
#include <maliit/plugins/abstractinputmethod.h>
#include <maliit/plugins/abstractinputmethodhost.h>

class FcitxBridge : public QObject {
    Q_OBJECT
    QPointer<MAbstractInputMethodHost> host;
    QProcess worker;
    int generation = 0;
    QString mode = "keyboard-us";
    bool ready = false;
    QString preedit;

    void send(QJsonObject message) {
        message["g"] = generation;
        worker.write(QJsonDocument(message).toJson(QJsonDocument::Compact) + '\n');
    }

    void compose(const QString &text, int byteOffset = -1) {
        if (preedit.isEmpty() && text.isEmpty()) return;
        preedit = text;
        int cursor = byteOffset < 0 ? text.size() :
                     QString::fromUtf8(text.toUtf8().left(byteOffset)).size();
        host->sendPreeditString(text, {{0, text.size(), Maliit::PreeditDefault}}, 0, 0, cursor);
    }

    void readMessages() {
        while (worker.canReadLine()) {
            const auto msg = QJsonDocument::fromJson(worker.readLine()).object();
            if (msg["ready"].toBool()) {
                emit methodsChanged(msg["methods"].toVariant().toList());
                if (!ready) {
                    ready = true;
                    emit available(true);
                }
                continue;
            }
            if (!host || msg["g"].toInt(-1) != generation || !allowed()) continue;
            if (msg.contains("commit")) {
                compose({});
                host->sendCommitString(msg["commit"].toString(), 0, 0, 0);
            } else if (msg.contains("preedit")) {
                compose(msg["preedit"].toString(), msg["cursor"].toInt());
            } else if (msg.contains("fallback")) {
                direct(msg["fallback"].toInt());
            } else if (msg.contains("candidates")) {
                emit panel(msg.toVariantMap());
            }
        }
    }

public:
    Q_INVOKABLE bool compactSize() const {
        return QSettings("MaliitFcitx5", "View").value("compact", false).toBool();
    }

    Q_INVOKABLE void saveSize(bool compact) {
        QSettings("MaliitFcitx5", "View").setValue("compact", compact);
    }

    Q_INVOKABLE void start(QObject *keyboard) {
        auto im = qobject_cast<MAbstractInputMethod *>(keyboard);
        if (!im || !im->inputMethodHost()) return;
        host = im->inputMethodHost();
        connect(&worker, &QProcess::readyReadStandardOutput, this, &FcitxBridge::readMessages);
        connect(&worker, qOverload<int, QProcess::ExitStatus>(&QProcess::finished), this, [this] {
            ready = false;
            if (host) compose({});
            emit available(false);
        });
        worker.setProcessChannelMode(QProcess::ForwardedErrorChannel);
        worker.start("/usr/bin/dbus-run-session", {"--", "/usr/bin/python3", "-I",
                     qEnvironmentVariable("KEYBOARD_PREFIX_PATH") + "/../backend.py"});
    }

    ~FcitxBridge() override {
        worker.closeWriteChannel();
        if (worker.state() != QProcess::NotRunning) worker.waitForFinished(2500);
    }

    Q_INVOKABLE bool allowed() const {
        if (!host) return false;
        bool valid = false;
        // Wayland auto-completion is independent of an explicit IM selection.
        // Browsers can disable completion for an ordinary text area.
        return !host->hiddenText(valid) && valid;
    }

    Q_INVOKABLE void reset(QString next) {
        ++generation;
        if (host) compose({});
        mode = next;
        if (ready) {
            bool valid = false;
            const bool predict = host && host->predictionEnabled(valid);
            send({{"mode", mode}, {"sensitive", !valid || !predict}});
        }
        emit panel({});
    }

    Q_INVOKABLE void choose(int index) { send({{"choose", index}}); }
    Q_INVOKABLE void page(int direction) { send({{"page", direction}}); }

    Q_INVOKABLE void key(int symbol) {
        if (ready && mode != "keyboard-us" && allowed()) send({{"key", symbol}});
        else direct(symbol);
    }

    Q_INVOKABLE void direct(int symbol, bool control = false) {
        if (!host) return;
        if (symbol >= 32 && symbol <= 126 && !control) {
            host->sendCommitString(QString(QChar(symbol)), 0, 0, 0);
            return;
        }
        // Kana conversion keys only apply to an active composition.
        if (symbol == 0xffc3 || symbol == 0xffc4) return;
        bool valid = false;
        // Kitty consumes IM commits for these control bytes. Arrow keys
        // continue to use key events so Kitty selects the escape sequence.
        if (host->contentType(valid) == Maliit::CustomContentType && valid && allowed()) {
            int code = 0;
            if (control && (symbol == 'b' || symbol == 'c')) code = symbol & 31;
            if (symbol == 0xff1b) code = 27;
            if (symbol == 0xff09) code = 9;
            if (code) {
                host->sendCommitString(QString(QChar(code)), 0, 0, 0);
                return;
            }
        }
        int qtKey = symbol;
        switch (symbol) {
        case 0xff08: qtKey = Qt::Key_Backspace; break;
        case 0xff0d: qtKey = Qt::Key_Return; break;
        case 0xff09: qtKey = Qt::Key_Tab; break;
        case 0xff1b: qtKey = Qt::Key_Escape; break;
        case 0xff51: qtKey = Qt::Key_Left; break;
        case 0xff52: qtKey = Qt::Key_Up; break;
        case 0xff53: qtKey = Qt::Key_Right; break;
        case 0xff54: qtKey = Qt::Key_Down; break;
        }
        for (auto type : {QEvent::KeyPress, QEvent::KeyRelease})
            host->sendKeyEvent(QKeyEvent(type, qtKey, control ? Qt::ControlModifier : Qt::NoModifier));
    }

signals:
    void panel(QVariantMap data);
    void available(bool value);
    void methodsChanged(QVariantList entries);
};

class BridgePlugin : public QQmlExtensionPlugin {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QQmlExtensionInterface_iid)
public:
    void registerTypes(const char *uri) override {
        qmlRegisterType<FcitxBridge>(uri, 1, 0, "FcitxBridge");
    }
};
#include "bridge.moc"
