public class TutorialMessage : MonoBehaviourExt
{
	public static bool waitTargetCompleted = true;

	public static string waitTargetTag = string.Empty;

	public static bool showTutorialLock;

	public static void ShowTutorialLock()
	{
		showTutorialLock = true;
	}

	public static void OnClickWaitTarget()
	{
		waitTargetCompleted = true;
	}
}
