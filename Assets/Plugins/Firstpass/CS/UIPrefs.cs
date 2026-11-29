public abstract class UIPrefs : MonoBehaviourExtHalf
{
	public void OnEnable()
	{
		GlobalEventsExt.OnSetKey += prefsUpdate;
	}

	public void OnDisable()
	{
		GlobalEventsExt.OnSetKey -= prefsUpdate;
	}

	public void OnSetValue()
	{
		prefsUpdate();
	}

	protected void prefsUpdate()
	{
		OnPrefsUpdate();
	}

	protected abstract void OnPrefsUpdate();
}
