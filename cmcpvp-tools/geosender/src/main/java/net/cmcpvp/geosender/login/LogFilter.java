package net.cmcpvp.geosender.login;

import org.apache.logging.log4j.Level;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Marker;
import org.apache.logging.log4j.core.LogEvent;
import org.apache.logging.log4j.core.Logger;
import org.apache.logging.log4j.core.LoggerContext;
import org.apache.logging.log4j.core.config.LoggerConfig;
import org.apache.logging.log4j.core.filter.AbstractFilter;
import org.apache.logging.log4j.message.Message;

import java.util.Locale;
import java.util.regex.Pattern;

/** Keeps passwords out of the console and log files ("Steve issued server command: /login hunter2"). */
final class LogFilter extends AbstractFilter {
    private static final Pattern SECRET = Pattern.compile(
            "issued server command: /(?:geosender:)?(?:login|l|log|register|reg|changepassword|changepw)(?:\\s|$)", Pattern.CASE_INSENSITIVE);
    private LoggerConfig root;

    void install() {
        try {
            LoggerContext ctx = (LoggerContext) LogManager.getContext(false);
            root = ctx.getConfiguration().getRootLogger();
            root.addFilter(this);
        } catch (Throwable ignored) {
            // another logging setup: Paper's own filter for these commands still applies
        }
    }

    void remove() {
        try { if (root != null) root.removeFilter(this); } catch (Throwable ignored) {}
    }

    private Result check(String s) {
        return s != null && s.toLowerCase(Locale.ROOT).contains("issued server command") && SECRET.matcher(s).find() ? Result.DENY : Result.NEUTRAL;
    }

    @Override public Result filter(LogEvent e) { return e == null || e.getMessage() == null ? Result.NEUTRAL : check(e.getMessage().getFormattedMessage()); }
    @Override public Result filter(Logger l, Level lv, Marker m, Message msg, Throwable t) { return msg == null ? Result.NEUTRAL : check(msg.getFormattedMessage()); }
    @Override public Result filter(Logger l, Level lv, Marker m, Object msg, Throwable t) { return msg == null ? Result.NEUTRAL : check(msg.toString()); }
    @Override public Result filter(Logger l, Level lv, Marker m, String msg, Object... p) { return check(msg); }
}
