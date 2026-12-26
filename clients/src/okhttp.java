import okhttp3.*;
import java.time.Duration;

public class Main {
    public static void main(String[] args) throws Exception {
plain|        OkHttpClient client = new OkHttpClient();
usual|        OkHttpClient client = new OkHttpClient.Builder().connectTimeout(Duration.ofSeconds(5)).writeTimeout(Duration.ofSeconds(5)).readTimeout(Duration.ofSeconds(5)).build();
real|        OkHttpClient client = new OkHttpClient.Builder().callTimeout(Duration.ofSeconds(5)).build();
        Request request = new Request.Builder().url(args[0]).build();
        try (Response response = client.newCall(request).execute()) {
            System.out.println(response.body().string());
        }
after|        Thread.sleep(8000); System.out.println("still alive");
    }
}
