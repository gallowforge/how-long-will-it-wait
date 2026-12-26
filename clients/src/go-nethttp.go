package main

import (
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
usual|	"time"
real|	"time"
)

func main() {
plain|	resp, err := http.Get(os.Args[1])
usual|	client := &http.Client{Timeout: 5 * time.Second}
usual|	resp, err := client.Get(os.Args[1])
real|	client := &http.Client{Timeout: 5 * time.Second}
real|	resp, err := client.Get(os.Args[1])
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
