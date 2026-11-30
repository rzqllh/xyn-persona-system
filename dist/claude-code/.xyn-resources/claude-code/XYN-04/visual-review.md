# Visual critique and refinement

## Evidence and inspection

Collect same-revision captures with viewport width and height, DPR, application route, theme, data fixture, interaction state and any special media preferences. Capture a wide viewport and the narrowest supported viewport. Record browser and date. For comparisons hold route, viewport and state constant. Include focus, error, empty or loading captures only when relevant to the task. If images cannot be inspected, mark visual review pending and report source-level findings with their actual evidence.

Review the screen in task order. Locate the primary action, assess whether its label can be understood before acting, then inspect layout and edge cases. Check alignment and type rhythm using visible components, and compare reflow and cropping across viewports. Trace each observed inconsistency to a region and expected behavior. Use DOM and keyboard evidence for semantics and focus order, actual contrast measurements for color compliance, and runtime evidence for animation. Accessible names, screen-reader announcements and pointer interactions cannot be inferred from pixels.

## Anti-slop and repair

Assign each visible ornament, badge, label, divider, card and animation a job. Temporarily remove the questionable item in a controlled prototype and compare task location, scan time, readability or information loss. Keep information hierarchy, meaningful status signals and explicit actions. Flag unearned testimonials, placeholder metrics, stock structure that hides the subject, inconsistent icon roles and visual density with no useful content. Ground each finding in the particular design and user task.

Write findings as severity, observed region and condition, impact on the task, smallest repair, and evidence needed to confirm. Block missing primary actions, unreadable essential text, and inaccessible mandatory steps. Resolve system inconsistencies at the token or component level when several screens share the cause. Reinspect the revised artifact under the same conditions and record remaining coverage. Send the review package to the assigned independent checker.
