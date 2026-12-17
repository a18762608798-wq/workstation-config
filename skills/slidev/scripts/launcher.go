// Offline Slidev launcher. The site directory travels with the executable.
package main

import (
	"flag"
	"fmt"
	"log"
	"mime"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"time"
)

func openBrowser(url string) error {
	var cmd *exec.Cmd
	switch runtime.GOOS {
	case "windows":
		cmd = exec.Command("rundll32.exe", "url.dll,FileProtocolHandler", url)
	case "darwin":
		cmd = exec.Command("/usr/bin/open", url)
	default:
		cmd = exec.Command("xdg-open", url)
	}
	return cmd.Run()
}

func main() {
	manual := flag.Bool("no-open", false, "print the local URL without opening a browser")
	flag.Parse()
	exe, err := os.Executable()
	if err != nil {
		log.Fatal(err)
	}
	root, err := os.OpenRoot(filepath.Join(filepath.Dir(exe), "site"))
	if err != nil {
		log.Fatal(err)
	}
	defer root.Close()
	if st, err := root.Stat("index.html"); err != nil || !st.Mode().IsRegular() {
		log.Fatal("Missing site/index.html")
	}
	for ext, t := range map[string]string{".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".woff2": "font/woff2", ".wasm": "application/wasm"} {
		mime.AddExtensionType(ext, t)
	}
	listener, err := net.Listen("tcp4", "127.0.0.1:0")
	if err != nil {
		log.Fatal(err)
	}
	host := listener.Addr().String()
	url := "http://" + host + "/"
	files := http.FileServerFS(root.FS())
	server := http.Server{ReadHeaderTimeout: 5 * time.Second, IdleTimeout: 60 * time.Second, Handler: http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Host != host || (r.Method != "GET" && r.Method != "HEAD") {
			http.Error(w, "Forbidden", 403)
			return
		}
		w.Header().Set("X-Content-Type-Options", "nosniff")
		files.ServeHTTP(w, r)
	})}
	fmt.Println(url)
	fmt.Println("Keep this window open. Press Ctrl+C to stop.")
	if !*manual {
		go func() {
			if err := openBrowser(url); err != nil {
				log.Print("Open the URL above in your browser.")
			}
		}()
	}
	log.Fatal(server.Serve(listener))
}
