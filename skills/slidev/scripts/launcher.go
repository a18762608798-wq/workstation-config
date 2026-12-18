// Offline Slidev launcher. The site directory travels with the executable.
package main

import (
	"bufio"
	"flag"
	"fmt"
	"io/fs"
	"log"
	"mime"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"runtime"
	"time"
)

func fatal(v ...any) {
	log.Print(v...)
	if runtime.GOOS == "windows" {
		fmt.Print("Press Enter to exit...")
		_, _ = bufio.NewReader(os.Stdin).ReadBytes('\n')
	}
	os.Exit(1)
}

func openSiteFS(dir string) (fs.FS, func(), error) {
	root, err := os.OpenRoot(dir)
	if err == nil {
		if st, err := root.Stat("index.html"); err != nil || !st.Mode().IsRegular() {
			_ = root.Close()
			return nil, nil, fmt.Errorf("Missing site/index.html")
		}
		return root.FS(), func() { _ = root.Close() }, nil
	}
	// Fallback for paths (e.g. UNC shares or virtual drives) where os.OpenRoot is unsupported.
	st, statErr := os.Stat(filepath.Join(dir, "index.html"))
	if statErr != nil || !st.Mode().IsRegular() {
		return nil, nil, fmt.Errorf("Missing site/index.html (%v)", err)
	}
	return os.DirFS(dir), func() {}, nil
}

func main() {
	manual := flag.Bool("no-open", false, "print the local URL without opening a browser")
	flag.Parse()
	exe, err := os.Executable()
	if err != nil {
		fatal(err)
	}
	siteFS, closeSite, err := openSiteFS(filepath.Join(filepath.Dir(exe), "site"))
	if err != nil {
		fatal(err)
	}
	defer closeSite()

	for ext, t := range map[string]string{
		".js":    "text/javascript",
		".mjs":   "text/javascript",
		".css":   "text/css",
		".woff2": "font/woff2",
		".wasm":  "application/wasm",
	} {
		mime.AddExtensionType(ext, t)
	}
	listener, err := net.Listen("tcp4", "127.0.0.1:0")
	if err != nil {
		fatal(err)
	}
	host := listener.Addr().String()
	url := "http://" + host + "/"
	files := http.FileServerFS(siteFS)
	server := http.Server{
		ReadHeaderTimeout: 5 * time.Second,
		IdleTimeout:       60 * time.Second,
		Handler: http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			if r.Host != host || (r.Method != "GET" && r.Method != "HEAD") {
				http.Error(w, "Forbidden", 403)
				return
			}
			w.Header().Set("X-Content-Type-Options", "nosniff")
			files.ServeHTTP(w, r)
		}),
	}
	fmt.Println(url)
	fmt.Println("Keep this window open. Press Ctrl+C to stop.")
	fmt.Println("If the browser does not open automatically, copy the URL above into your browser.")
	if !*manual {
		go func() {
			time.Sleep(80 * time.Millisecond)
			if err := openBrowser(url); err != nil {
				log.Printf("Could not open browser automatically (%v). Open the URL above manually.", err)
			}
		}()
	}
	fatal(server.Serve(listener))
}
