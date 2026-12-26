import org.apache.hc.client5.http.classic.methods.HttpGet;
import org.apache.hc.client5.http.config.RequestConfig;
import org.apache.hc.client5.http.impl.classic.*;
import org.apache.hc.core5.http.io.entity.EntityUtils;
import org.apache.hc.core5.util.Timeout;

public class Main {
    public static void main(String[] args) throws Exception {
        try (CloseableHttpClient httpclient = HttpClients.createDefault()) {
            HttpGet httpget = new HttpGet(args[0]);
usual|            httpget.setConfig(RequestConfig.custom().setResponseTimeout(Timeout.ofSeconds(5)).build());
real|            new java.util.Timer(true).schedule(new java.util.TimerTask() { public void run() { httpget.abort(); } }, 5000);
plain|            String body = httpclient.execute(httpget, response -> EntityUtils.toString(response.getEntity()));
usual|            String body = httpclient.execute(httpget, response -> EntityUtils.toString(response.getEntity()));
real|            String body = httpclient.execute(httpget, response -> EntityUtils.toString(response.getEntity()));
line|            java.util.Timer timer = new java.util.Timer(true);
line|            timer.schedule(new java.util.TimerTask() { public void run() { httpget.abort(); } }, 5000);
line|            String body;
line|            try { body = httpclient.execute(httpget, response -> EntityUtils.toString(response.getEntity())); }
line|            finally { timer.cancel(); }
            System.out.println(body);
after|            Thread.sleep(8000); System.out.println("still alive");
        }
    }
}
