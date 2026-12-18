//go:build windows

package main

import (
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"unsafe"
)

func openBrowser(url string) error {
	var errs []string

	if err := shellExecuteOpen(url); err == nil {
		return nil
	} else {
		errs = append(errs, err.Error())
	}

	if err := cmdStartOpen(url); err == nil {
		return nil
	} else {
		errs = append(errs, err.Error())
	}

	if err := directBrowserOpen(url); err == nil {
		return nil
	} else {
		errs = append(errs, err.Error())
	}

	return fmt.Errorf("%s", strings.Join(errs, "; "))
}

func shellExecuteOpen(url string) error {
	verb, err := syscall.UTF16PtrFromString("open")
	if err != nil {
		return fmt.Errorf("ShellExecuteW verb: %w", err)
	}
	target, err := syscall.UTF16PtrFromString(url)
	if err != nil {
		return fmt.Errorf("ShellExecuteW url: %w", err)
	}
	proc := syscall.NewLazyDLL("shell32.dll").NewProc("ShellExecuteW")
	const swShowNormal = 1
	r1, _, callErr := proc.Call(
		0,
		uintptr(unsafe.Pointer(verb)),
		uintptr(unsafe.Pointer(target)),
		0,
		0,
		swShowNormal,
	)
	if r1 <= 32 {
		if errno, ok := callErr.(syscall.Errno); ok && errno != 0 {
			return fmt.Errorf("ShellExecuteW code %d (%v)", r1, errno)
		}
		return fmt.Errorf("ShellExecuteW code %d", r1)
	}
	return nil
}

func cmdStartOpen(url string) error {
	cmd := exec.Command("cmd.exe", "/d", "/c", "start", "", url)
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	if err := cmd.Run(); err != nil {
		return fmt.Errorf("cmd start: %w", err)
	}
	return nil
}

func directBrowserOpen(url string) error {
	candidates := []string{}
	for _, name := range []string{"msedge.exe", "chrome.exe"} {
		if path, err := exec.LookPath(name); err == nil {
			candidates = append(candidates, path)
		}
	}
	addIfExists := func(base string, elem ...string) {
		if base == "" {
			return
		}
		p := filepath.Join(append([]string{base}, elem...)...)
		if st, err := os.Stat(p); err == nil && !st.IsDir() {
			candidates = append(candidates, p)
		}
	}
	pf86 := os.Getenv("ProgramFiles(x86)")
	pf := os.Getenv("ProgramFiles")
	localApp := os.Getenv("LocalAppData")
	addIfExists(pf86, "Microsoft", "Edge", "Application", "msedge.exe")
	addIfExists(pf, "Microsoft", "Edge", "Application", "msedge.exe")
	addIfExists(localApp, "Microsoft", "Edge", "Application", "msedge.exe")
	addIfExists(pf, "Google", "Chrome", "Application", "chrome.exe")
	addIfExists(pf86, "Google", "Chrome", "Application", "chrome.exe")
	addIfExists(localApp, "Google", "Chrome", "Application", "chrome.exe")

	seen := map[string]bool{}
	var lastErr error
	for _, bin := range candidates {
		key := strings.ToLower(bin)
		if seen[key] {
			continue
		}
		seen[key] = true
		cmd := exec.Command(bin, url)
		if err := cmd.Start(); err == nil {
			go func() { _ = cmd.Wait() }()
			return nil
		} else {
			lastErr = err
		}
	}
	if lastErr != nil {
		return fmt.Errorf("direct browser launch: %w", lastErr)
	}
	return fmt.Errorf("no Edge/Chrome executable found")
}
