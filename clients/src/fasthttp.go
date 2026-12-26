package main

import (
	"fmt"
	"log"
	"os"
usual|	"time"
real|	"time"

	"github.com/valyala/fasthttp"
)

func main() {
plain|	_, body, err := fasthttp.Get(nil, os.Args[1])
usual|	_, body, err := fasthttp.GetTimeout(nil, os.Args[1], 5*time.Second)
real|	_, body, err := fasthttp.GetTimeout(nil, os.Args[1], 5*time.Second)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(string(body))
after|	time.Sleep(8 * time.Second); fmt.Println("still alive")
}
