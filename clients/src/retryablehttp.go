package main

import (
real|	"context"
	"fmt"
	"io"
	"log"
	"os"
usual|	"time"
real|	"time"

	"github.com/hashicorp/go-retryablehttp"
)

func main() {
plain|	resp, err := retryablehttp.Get(os.Args[1])
usual|	client := retryablehttp.NewClient()
usual|	client.HTTPClient.Timeout = 5 * time.Second
usual|	resp, err := client.Get(os.Args[1])
real|	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
real|	defer cancel()
real|	req, err := retryablehttp.NewRequestWithContext(ctx, "GET", os.Args[1], nil)
real|	if err != nil {
real|		log.Fatal(err)
real|	}
real|	resp, err := retryablehttp.NewClient().Do(req)
	if err != nil {
		log.Fatal(err)
	}
	defer resp.Body.Close()
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(string(body))
after|	time.Sleep(8 * time.Second); fmt.Println("still alive")
}
