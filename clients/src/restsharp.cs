using RestSharp;
plain|var client = new RestClient(args[0]);
usual|var client = new RestClient(new RestClientOptions(args[0]) { Timeout = TimeSpan.FromSeconds(5) });
real|var client = new RestClient(new RestClientOptions(args[0]) { Timeout = TimeSpan.FromSeconds(5) });
var response = await client.GetAsync(new RestRequest(""));
Console.WriteLine(response.Content);
after|await Task.Delay(8000); Console.WriteLine("still alive");
