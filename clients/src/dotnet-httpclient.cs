HttpClient client = new();
usual|client.Timeout = TimeSpan.FromSeconds(5);
real|client.Timeout = TimeSpan.FromSeconds(5);
string body = await client.GetStringAsync(args[0]);
Console.WriteLine(body);
after|await Task.Delay(8000); Console.WriteLine("still alive");
