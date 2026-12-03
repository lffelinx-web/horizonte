#import <UIKit/UIKit.h>

// A short, light tap felt in the hand (used when a long press starts a multi-tile action).
extern "C" void HorizonteHapticTap()
{
    dispatch_async(dispatch_get_main_queue(), ^{
        UIImpactFeedbackGenerator *g = [[UIImpactFeedbackGenerator alloc] initWithStyle:UIImpactFeedbackStyleMedium];
        [g prepare];
        [g impactOccurred];
    });
}
