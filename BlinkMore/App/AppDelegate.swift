//
//  AppDelegate.swift
//  BlinkMore
//
//  Created by oxremy on 2/24/25.
//

import Foundation
import AppKit
import SwiftUI

class AppDelegate: NSObject, NSApplicationDelegate {
    private var statusBarController: StatusBarController!
    private var preferencesService = PreferencesService.shared
    private var permissionsService = PermissionsService.shared
    
    func applicationDidFinishLaunching(_ notification: Notification) {
        // Make sure core services are initialized first
        _ = PermissionsService.shared
        _ = PowerMonitorService.shared
        
        // Initialize status bar controller - but don't start camera access immediately
        statusBarController = StatusBarController()
        
        // Show onboarding for first-time users
        if !preferencesService.hasShownOnboarding {
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { [weak self] in
                self?.showOnboarding()
            }
        } else {
            // If onboarding already completed, initialize active mode (respecting battery state)
            verifyPermissions {
                self.statusBarController.initializeServicesOnLaunch()
            }
        }
    }
    
    private func verifyPermissions(completion: @escaping () -> Void = {}) {
        // If on battery with auto-pause enabled, don't prompt for camera on launch
        if PowerMonitorService.shared.isOnBattery && preferencesService.autoPauseCameraOnBattery {
            DispatchQueue.main.async {
                completion()
            }
            return
        }
        
        // Check if eye tracking is enabled but camera permission is not granted
        if preferencesService.eyeTrackingEnabled {
            permissionsService.checkCameraAccess { [weak self] granted in
                if !granted {
                    // Update preferences to disable eye tracking if permissions not granted
                    DispatchQueue.main.async {
                        self?.preferencesService.eyeTrackingEnabled = false
                    }
                }
                
                // Call completion handler regardless of permission state
                DispatchQueue.main.async {
                    completion()
                }
            }
        } else {
            // If eye tracking is not enabled, still call completion
            DispatchQueue.main.async {
                completion()
            }
        }
    }
    
    private func showOnboarding() {
        OnboardingWindowController.show { [weak self] in
            // Onboarding completed or dismissed
            self?.verifyPermissions {
                // Initialize services after permissions verified
                self?.statusBarController.initializeServicesOnLaunch()
            }
        }
    }
    
    func applicationWillTerminate(_ notification: Notification) {
        print("Application will terminate - starting cleanup")
        
        // Give status bar controller a chance to clean up resources
        statusBarController.prepareForAppTermination()
        
        // Wait briefly to allow cleanup to complete
        Thread.sleep(forTimeInterval: 0.2)
        
        print("Application termination cleanup completed")
    }
} 