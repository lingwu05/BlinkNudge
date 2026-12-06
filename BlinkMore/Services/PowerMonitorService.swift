//
//  PowerMonitorService.swift
//  BlinkMore
//
//  Monitors macOS AC/Battery power source changes via IOKit.
//

import Foundation
import AppKit
import Combine
import IOKit.ps

final class PowerMonitorService: ObservableObject {
    static let shared = PowerMonitorService()
    
    @Published private(set) var isOnBattery: Bool = false
    
    private var runLoopSource: CFRunLoopSource?
    
    private init() {
        isOnBattery = Self.queryIsOnBattery()
        startMonitoring()
        
        NSWorkspace.shared.notificationCenter.addObserver(
            self,
            selector: #selector(handleSystemWake),
            name: NSWorkspace.didWakeNotification,
            object: nil
        )
    }
    
    deinit {
        stopMonitoring()
        NSWorkspace.shared.notificationCenter.removeObserver(self)
    }
    
    static func queryIsOnBattery() -> Bool {
        guard let snapshot = IOPSCopyPowerSourcesInfo()?.takeRetainedValue(),
              let powerSourceType = IOPSGetProvidingPowerSourceType(snapshot)?.takeRetainedValue() as String? else {
            return false
        }
        return powerSourceType == kIOPSBatteryPowerValue
    }
    
    func refreshPowerState() {
        let onBattery = Self.queryIsOnBattery()
        DispatchQueue.main.async { [weak self] in
            guard let self = self else { return }
            if self.isOnBattery != onBattery {
                self.isOnBattery = onBattery
                print("Power source changed: \(onBattery ? "Battery" : "AC Power")")
            }
        }
    }
    
    private func startMonitoring() {
        let context = Unmanaged.passUnretained(self).toOpaque()
        let callback: IOPowerSourceCallbackType = { context in
            guard let context = context else { return }
            let monitor = Unmanaged<PowerMonitorService>.fromOpaque(context).takeUnretainedValue()
            monitor.refreshPowerState()
        }
        
        if let source = IOPSNotificationCreateRunLoopSource(callback, context)?.takeRetainedValue() {
            runLoopSource = source
            CFRunLoopAddSource(CFRunLoopGetMain(), source, .commonModes)
            print("Started IOKit power source monitoring (initial: \(isOnBattery ? "Battery" : "AC Power"))")
        }
    }
    
    private func stopMonitoring() {
        if let source = runLoopSource {
            CFRunLoopRemoveSource(CFRunLoopGetMain(), source, .commonModes)
            runLoopSource = nil
        }
    }
    
    @objc private func handleSystemWake() {
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { [weak self] in
            self?.refreshPowerState()
        }
    }
}
