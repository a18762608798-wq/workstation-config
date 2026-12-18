//go:build !windows

package main

import (
	"os/exec"
	"runtime"
)

func openBrowser(url string) error {
	var cmd *exec.Cmd
	if runtime.GOOS == "darwin" {
		cmd = exec.Command("/usr/bin/open", url)
	} else {
		cmd = exec.Command("xdg-open", url)
	}
	return cmd.Run()
}
