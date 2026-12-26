import java.io.*;
import java.net.*;

public class Main {
    public static void main(String[] args) throws Exception {
        HttpURLConnection con = (HttpURLConnection) URI.create(args[0]).toURL().openConnection();
usual|        con.setConnectTimeout(5000); con.setReadTimeout(5000);
real|        new java.util.Timer(true).schedule(new java.util.TimerTask() { public void run() { con.disconnect(); } }, 5000);
hard|        new java.util.Timer(true).schedule(new java.util.TimerTask() { public void run() { System.exit(1); } }, 5000);
line|        java.util.Timer timer = new java.util.Timer(true);
line|        timer.schedule(new java.util.TimerTask() { public void run() { System.exit(1); } }, 5000);
        try (InputStream in = con.getInputStream()) {
            System.out.println(new String(in.readAllBytes()));
        }
line|        finally { timer.cancel(); }
after|        Thread.sleep(8000); System.out.println("still alive");
    }
}
