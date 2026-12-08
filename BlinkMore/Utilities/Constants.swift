//
//  Constants.swift
//  BlinkMore
//
//  Created by oxremy on 2/24/25.
//

import Foundation
import SwiftUI

enum Constants {
    // Default preferences
    static let defaultFadeSpeed: Double = 3.0 // seconds
    static let minFadeSpeed: Double = 1.0
    static let maxFadeSpeed: Double = 5.0
    
    static let defaultBlinkThreshold: Double = 7.0 // seconds
    static let minBlinkThreshold: Double = 3.0
    static let maxBlinkThreshold: Double = 12.0
    
    // EAR sensitivity constants - adjusted for 3 discrete steps
    static let defaultEARSensitivity: Double = 0.16 // medium sensitivity
    static let minEARSensitivity: Double = 0.1 // high sensitivity (lower threshold = more sensitive)
    static let maxEARSensitivity: Double = 0.22 // low sensitivity
    
    static let defaultFadeColor: NSColor = .black
    static let defaultEyeTrackingEnabled: Bool = false
    
    // Power & Camera-Free Mode defaults
    static let defaultAutoPauseCameraOnBattery: Bool = true
    static let defaultAutoSwitchToCameraFreeOnBattery: Bool = false
    static let defaultCameraFreeModeEnabled: Bool = false
    static let defaultCameraFreeInterval: Double = 15.0 // seconds
    static let minCameraFreeInterval: Double = 5.0
    static let maxCameraFreeInterval: Double = 60.0
    static let cameraFreeIntervalStep: Double = 5.0
    
    // Gentle pulse styling for Camera-Free Mode (no camera to dismiss full fade)
    static let cameraFreePulsePeakOpacity: Double = 0.22
    static let cameraFreePulseFadeIn: Double = 0.45
    static let cameraFreePulseHold: Double = 0.15
    static let cameraFreePulseFadeOut: Double = 0.55
    static let cameraFreeIdleThreshold: TimeInterval = 300.0 // Skip pulse if idle >= 5 min
    
    // UserDefaults keys
    enum UserDefaultsKeys {
        static let fadeSpeed = "fadeSpeed"
        static let blinkThreshold = "blinkThreshold"
        static let fadeColor = "fadeColor"
        static let eyeTrackingEnabled = "eyeTrackingEnabled"
        static let hasShownOnboarding = "hasShownOnboarding"
        static let earSensitivity = "earSensitivity"
        static let selectedCameraID = "selectedCameraID"
        static let autoPauseCameraOnBattery = "autoPauseCameraOnBattery"
        static let autoSwitchToCameraFreeOnBattery = "autoSwitchToCameraFreeOnBattery"
        static let cameraFreeModeEnabled = "cameraFreeModeEnabled"
        static let cameraFreeInterval = "cameraFreeInterval"
    }
    
    // Animation constants
    static let fadeInDuration: Double = 1.0 // Will be replaced with user preference
    static let fadeOutDuration: Double = 0.05 // Instant fade out (50ms)
    
    // Timeout constants
    static let fadeTimeoutDuration: Double = 6.0 // Auto-disable eye tracking after 6 seconds of continuous fade
    
    // URLs
    static let authorURL = URL(string: "https://github.com/lingwu05/BlinkNudge")!
} 