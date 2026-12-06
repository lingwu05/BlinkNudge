//
//  CameraFreeReminderService.swift
//  BlinkMore
//
//  Zero-camera, ultra-low-power periodic gentle blink reminder for on-the-go use.
//

import Foundation
import AppKit
import Combine
import CoreGraphics

final class CameraFreeReminderService: ObservableObject {
    @Published private(set) var isRunning: Bool = false
    
    private var reminderTimer: Timer?
    private var isPausedForSleep: Bool = false
    private let preferencesService = PreferencesService.shared
    private let fadeService = FadeService.shared
    private var cancellables = Set<AnyCancellable>()
    
    init() {
        NSWorkspace.shared.notificationCenter.addObserver(
            self,
            selector: #selector(handleSystemSleep),
            name: NSWorkspace.willSleepNotification,
            object: nil
        )
        
        NSWorkspace.shared.notificationCenter.addObserver(
            self,
            selector: #selector(handleSystemWake),
            name: NSWorkspace.didWakeNotification,
            object: nil
        )
        
        preferencesService.$cameraFreeInterval
            .dropFirst()
            .removeDuplicates()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in
                guard let self = self, self.isRunning, !self.isPausedForSleep else { return }
                self.scheduleTimer()
            }
            .store(in: &cancellables)
    }
    
    deinit {
        stop()
        NSWorkspace.shared.notificationCenter.removeObserver(self)
        cancellables.removeAll()
    }
    
    func start() {
        DispatchQueue.main.async { [weak self] in
            guard let self = self else { return }
            self.isPausedForSleep = false
            self.isRunning = true
            self.scheduleTimer()
            print("Camera-free mode started (interval: \(self.preferencesService.cameraFreeInterval)s)")
        }
    }
    
    func stop() {
        DispatchQueue.main.async { [weak self] in
            guard let self = self else { return }
            self.reminderTimer?.invalidate()
            self.reminderTimer = nil
            self.isPausedForSleep = false
            self.isRunning = false
            self.fadeService.cancelGentlePulse()
            print("Camera-free mode stopped")
        }
    }
    
    func prepareForTermination() {
        reminderTimer?.invalidate()
        reminderTimer = nil
        isRunning = false
        fadeService.cancelGentlePulse()
    }
    
    private func scheduleTimer() {
        reminderTimer?.invalidate()
        let interval = max(Constants.minCameraFreeInterval, preferencesService.cameraFreeInterval)
        let timer = Timer.scheduledTimer(withTimeInterval: interval, repeats: true) { [weak self] _ in
            self?.handleTimerFired()
        }
        timer.tolerance = min(1.0, interval * 0.1)
        RunLoop.main.add(timer, forMode: .common)
        reminderTimer = timer
    }
    
    private func handleTimerFired() {
        guard isRunning, !isPausedForSleep else { return }
        
        // Skip pulsing if the user has been away from keyboard/mouse for an extended period
        if currentSystemIdleSeconds() >= Constants.cameraFreeIdleThreshold {
            return
        }
        
        fadeService.pulseGentleFade(
            peakOpacity: Constants.cameraFreePulsePeakOpacity,
            fadeInDuration: Constants.cameraFreePulseFadeIn,
            holdDuration: Constants.cameraFreePulseHold,
            fadeOutDuration: Constants.cameraFreePulseFadeOut
        )
    }
    
    private func currentSystemIdleSeconds() -> TimeInterval {
        let trackedEvents: [CGEventType] = [
            .mouseMoved,
            .leftMouseDown,
            .rightMouseDown,
            .keyDown,
            .scrollWheel,
            .flagsChanged
        ]
        
        let idleTimes = trackedEvents.map {
            CGEventSource.secondsSinceLastEventType(.combinedSessionState, eventType: $0)
        }
        return idleTimes.min() ?? 0
    }
    
    @objc private func handleSystemSleep() {
        guard isRunning else { return }
        isPausedForSleep = true
        reminderTimer?.invalidate()
        reminderTimer = nil
        fadeService.cancelGentlePulse()
    }
    
    @objc private func handleSystemWake() {
        guard isRunning else { return }
        isPausedForSleep = false
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) { [weak self] in
            guard let self = self, self.isRunning, !self.isPausedForSleep else { return }
            self.scheduleTimer()
        }
    }
}
