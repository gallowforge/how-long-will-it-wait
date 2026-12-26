package main

import (
	"fmt"
	"log"
	"os"
usual|	"time"
real|	"time"

	"github.com/go-resty/resty/v2"
)

func main() {
	client := resty.New()
usual|	client.SetTimeout(5 * time.Second)
real|	client.SetTimeout(5 * time.Second)
	resp, err := client.R().Get(os.Args[1])
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(resp)
after|	time.Sleep(8 * time.Second); fmt.Println("still alive")
}
