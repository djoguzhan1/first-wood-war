public abstract class WindowExt : IgnoreTime
{
	public void hideExt()
	{
		hide();
	}

	public void showExt()
	{
		show();
	}

	public void showExt(float time)
	{
		show(time);
	}

	protected abstract void hide();

	protected abstract void show();

	protected abstract void show(float time);
}
